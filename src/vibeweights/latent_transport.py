"""Bounded serialized activation messages for independently loaded frozen spans.

Trusted local integrity/provenance, not authentication or a network protocol.
Native same-source routes and explicitly admitted bridge hops only.
"""
import hashlib
import json
import struct
import torch
from safetensors.torch import save,load
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import FragmentStore,_hash,_hf
from .latent_bridge import LatentBridge,_binding

CONTRACT='latent-packet-v1'
MAX_HEADER=65536
MAX_PAYLOAD=4*128*4096*4+65536


def _sha(data):return hashlib.sha256(data).hexdigest()


def _hidden(h):
    if (not isinstance(h,torch.Tensor) or h.ndim!=3 or h.dtype!=torch.float32
        or not 1<=h.shape[0]<=4 or not 1<=h.shape[1]<=128 or not 1<=h.shape[2]<=4096
        or not torch.isfinite(h).all()):
        raise ContractError('latent packet tensor contract')
    return h.detach().cpu().contiguous()


def _encode(meta,hidden):
    h=_hidden(hidden);payload=save({'latent':h})
    if len(payload)>MAX_PAYLOAD:raise ContractError('latent packet payload bound')
    m={**meta,'shape':list(h.shape),'dtype':'float32','payload_sha256':_sha(payload)}
    header=json.dumps({'meta':m,'sha256':_hash(m)},sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
    if not 1<=len(header)<=MAX_HEADER:raise ContractError('latent packet header bound')
    return struct.pack('>I',len(header))+header+payload


def decode_packet(packet):
    if type(packet) is not bytes or not 5<=len(packet)<=4+MAX_HEADER+MAX_PAYLOAD:
        raise ContractError('latent packet byte bound')
    n=struct.unpack('>I',packet[:4])[0]
    if not 1<=n<=MAX_HEADER or not 1<=len(packet)-4-n<=MAX_PAYLOAD:
        raise ContractError('latent packet framing')
    try:
        envelope=json.loads(packet[4:4+n]);m=envelope['meta'];payload=packet[4+n:]
        if (type(envelope) is not dict or set(envelope)!={'meta','sha256'}
            or type(m) is not dict or set(m)!={'contract','session','episode','store_sha256','boundary','route','shape','dtype','payload_sha256'}
            or m['contract']!=CONTRACT or _hash(m)!=envelope['sha256']
            or m['payload_sha256']!=_sha(payload) or m['dtype']!='float32'
            or type(m['boundary']) is not int or type(m['route']) is not list or not 1<=len(m['route'])<=64):
            raise ContractError('latent packet envelope integrity')
        identifier(m['session']);identifier(m['episode'])
        tensors=load(payload)
        if set(tensors)!={'latent'}:raise ContractError('latent packet tensor keys')
        h=_hidden(tensors['latent'])
        if list(h.shape)!=m['shape']:raise ContractError('latent packet shape binding')
    except ContractError:raise
    except Exception as exc:raise ContractError('latent packet decode') from exc
    return m,h


class LatentTransport:
    """Independent recipient verifies exact source route and consumes bytes."""
    def __init__(self,store,*,approved_bridges=()):
        if not isinstance(store,FragmentStore):raise ContractError('latent transport store')
        self.store=store;self.store_sha=_hash(store.manifest);self.bridges={}
        for bridge in approved_bridges:
            if not isinstance(bridge,LatentBridge):raise ContractError('latent transport approved bridge')
            bridge.assert_live()
            b=bridge.binding
            if b!=_binding(store,b['source_stop'],b['target_start']):
                raise ContractError('latent transport bridge source')
            if bridge.manifest_sha256 in self.bridges:raise ContractError('duplicate latent transport bridge')
            self.bridges[bridge.manifest_sha256]=bridge

    def _live(self):
        if _hash(self.store.manifest)!=self.store_sha:raise ContractError('latent transport store changed')

    def _span(self,start,stop):
        return {'kind':'span','start':start,'stop':stop,
                'blocks':[b['sha256'] for b in self.store.manifest['blocks'][start:stop]]}

    def _bridge_step(self,bridge):
        bridge.assert_live()
        b=bridge.binding
        if b!=_binding(self.store,b['source_stop'],b['target_start']):
            raise ContractError('latent transport bridge source')
        return {'kind':'bridge','start':b['source_stop'],'stop':b['target_start'],
                'manifest_sha256':bridge.manifest_sha256,'artifact_sha256':bridge.manifest['artifact_sha256']}

    def _read(self,packet,session,episode):
        self._live()
        identifier(session);identifier(episode)
        m,h=decode_packet(packet);c=self.store.config
        if (m['session']!=session or m['episode']!=episode or m['store_sha256']!=self.store_sha
            or h.shape[2]!=c.hidden_size or h.shape[1]>min(self.store.max_tokens,c.max_position_embeddings)):
            raise ContractError('latent packet recipient identity')
        last=0
        for step in m['route']:
            if type(step) is not dict or type(step.get('start')) is not int or type(step.get('stop')) is not int:
                raise ContractError('latent packet route')
            start,stop=step['start'],step['stop']
            if start!=last or not 0<=start<stop<=c.num_hidden_layers:
                raise ContractError('latent packet route continuity')
            if step.get('kind')=='span':
                if step!=self._span(start,stop):raise ContractError('latent packet block provenance')
            elif step.get('kind')=='bridge':
                if type(step.get('manifest_sha256')) is not str:raise ContractError('latent packet bridge identity')
                bridge=self.bridges.get(step['manifest_sha256'])
                if bridge is None or step!=self._bridge_step(bridge):
                    raise ContractError('latent packet bridge not approved')
            else:raise ContractError('latent packet route kind')
            last=stop
        if last!=m['boundary']:raise ContractError('latent packet boundary binding')
        return m,h.to(self.store.device)

    def _emit(self,session,episode,route,h):
        return _encode({'contract':CONTRACT,'session':session,'episode':episode,
            'store_sha256':self.store_sha,'boundary':route[-1]['stop'],'route':route},h)

    @torch.inference_mode()
    def start(self,tokens,stop,*,session,episode):
        self._live();identifier(session);identifier(episode);c=self.store.config
        if (type(tokens) not in (tuple,list) or not 1<=len(tokens)<=min(self.store.max_tokens,c.max_position_embeddings)
            or any(type(t) is not int or not 0<=t<c.vocab_size for t in tokens)):
            raise ContractError('latent packet native tokens')
        span=self.store.load_span(0,stop)
        embed=self.store._load(self.store.manifest['embedding'])['weight'].to(self.store.device,dtype=torch.float32)
        h=span.forward(torch.nn.functional.embedding(torch.tensor([tokens],device=self.store.device),embed))
        return self._emit(session,episode,[self._span(0,stop)],h)

    @torch.inference_mode()
    def advance(self,packet,stop,*,session,episode):
        m,h=self._read(packet,session,episode);start=m['boundary']
        span=self.store.load_span(start,stop)
        return self._emit(session,episode,[*m['route'],self._span(start,stop)],span.forward(h))

    @torch.inference_mode()
    def translate(self,packet,bridge_sha,*,session,episode):
        m,h=self._read(packet,session,episode)
        if type(bridge_sha) is not str:raise ContractError('latent packet bridge identity')
        bridge=self.bridges.get(bridge_sha)
        if bridge is None:raise ContractError('latent packet bridge not approved')
        step=self._bridge_step(bridge)
        if step['start']!=m['boundary']:raise ContractError('latent packet bridge boundary')
        return self._emit(session,episode,[*m['route'],step],bridge.forward(h))

    @torch.inference_mode()
    def logits(self,packet,*,session,episode):
        m,h=self._read(packet,session,episode)
        if m['boundary']!=self.store.config.num_hidden_layers:
            raise ContractError('latent packet terminal boundary')
        c=self.store.config;_,_,_,_,Norm=_hf()
        norm=Norm(c.hidden_size,eps=c.rms_norm_eps)
        norm.load_state_dict(self.store._load(self.store.manifest['norm']),strict=True)
        norm=norm.to(self.store.device,dtype=torch.float32).eval().requires_grad_(False)
        embed=self.store._load(self.store.manifest['embedding'])['weight'].to(self.store.device,dtype=torch.float32)
        return torch.nn.functional.linear(norm(h),embed).cpu()
