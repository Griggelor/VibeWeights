"""Experimental Olmicro expert with uniform, loss-checked tokenizer transport.

No skill label, fixed port or goal feature. Unknown competence; independent
oracle remains mandatory. Same frozen prefix for every representable segment,
fresh recurrent state each call, generic seeded multi-output readout.
"""
import json
import math
import re
from pathlib import Path
import torch
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .coalition import Cooperation
from .qwen3_fragments import MODEL_ID,REVISION as QWEN_REVISION,_hash,_write
from .fragment_multiport import unpack_ports,pack_ports
from .fragment_adapters import pool_latent
from .olmicro_native import NativeOlmicroPrefix
from .olmicro_reference import MAX_TOKENS,DEPTH
from safetensors.torch import save_file,load_file

CONTRACT="olmicro-experimental-multiport-v1"
TRANSPORT="exact-token-roundtrip-v1"
MODEL_REVISION="04437a6ce781aa9fbd3063f74d372cf7e1999c06"
MATERIAL_SHA="7da5cf3f2b39449c69b942a2b5871bebf2b8f623d249af05b5f7ee55309606d3"
TARGET_TOKENIZER_SHA="18e309ad7f9c60037eaf26aca401a96128187cad2bdfa01a508dca7526bf6300"
THRESHOLD=.8
MAX_TEXT_BYTES=4096

class ExactTokenTransport:
    def __init__(self,source,target,*,source_sha256):
        from tokenizers import Tokenizer
        self.source=Path(source);self.target=Path(target)
        if (type(source_sha256) is not str or not re.fullmatch("[0-9a-f]{64}",source_sha256)
            or any(p.is_symlink() or not p.is_file() or p.stat().st_size>32*1024**2 for p in (self.source,self.target))
            or digest(self.source)!=source_sha256 or digest(self.target)!=TARGET_TOKENIZER_SHA):
            raise ContractError("Olmicro transport tokenizer identity")
        self._source=Tokenizer.from_file(str(self.source));self._target=Tokenizer.from_file(str(self.target))
        self._source.no_padding();self._source.no_truncation()
        self._target.no_padding();self._target.no_truncation()
        self.spec={"contract":TRANSPORT,"source_model":MODEL_ID,"source_revision":QWEN_REVISION,
                   "source_sha256":source_sha256,"target_revision":MODEL_REVISION,"target_sha256":TARGET_TOKENIZER_SHA,
                   "max_target_tokens":MAX_TOKENS,"max_text_bytes":MAX_TEXT_BYTES}
        self.sha256=_hash(self.spec)
        self._live=(_hash(self._source.to_str()),_hash(self._target.to_str()))

    def assert_live(self):
        if _hash(self.spec)!=self.sha256:
            raise ContractError("Olmicro transport changed")
        # Runtime owner owns both Tokenizer objects. Re-check actual bytes
        # and their serialized runtime configurations at admission/reload.
    def assert_admission(self):
        self.assert_live()
        if (digest(self.source)!=self.spec["source_sha256"] or digest(self.target)!=self.spec["target_sha256"]
            or (_hash(self._source.to_str()),_hash(self._target.to_str()))!=self._live):
            raise ContractError("Olmicro transport changed")

    def represent(self,segment):
        self.assert_live()
        if type(segment) not in (tuple,list) or not 1<=len(segment)<=63 or any(type(t) is not int or t<0 for t in segment):
            raise ContractError("Olmicro transport input")
        if any(self._source.id_to_token(t) is None for t in segment):return None
        text=self._source.decode(list(segment),skip_special_tokens=False)
        if not text or len(text.encode("utf-8"))>MAX_TEXT_BYTES or "\ufffd" in text:return None
        if tuple(self._source.encode(text,add_special_tokens=False).ids)!=tuple(segment):return None
        target=self._target.encode(text,add_special_tokens=False).ids
        if not 1<=len(target)<=MAX_TOKENS or any(not 0<=t<100352 for t in target):return None
        if self._target.decode(target,skip_special_tokens=False)!=text:return None
        return tuple(target)

def _source(kernel,transport,count):
    if (type(kernel) is not NativeOlmicroPrefix or kernel.sha256!=MATERIAL_SHA
        or type(transport) is not ExactTokenTransport or type(count) is not int or not 3<=count<=8):
        raise ContractError("Olmicro experimental source")
    return {"model_revision":MODEL_REVISION,"material_sha256":kernel.sha256,
            "transport":transport.spec,"transport_sha256":transport.sha256,
            "feature_mode":"segment-mean-last-v1","feature_width":2*count*kernel.config.hidden}

def _seeded(count,width,seed):
    if type(seed) is not int or not 0<=seed<2**63:raise ContractError("Olmicro readout seed")
    g=torch.Generator().manual_seed(seed)
    return {"w":torch.randn(count,width,generator=g),"b":torch.zeros(count)}

def stage_olmicro(kernel,transport,output,*,id,count,seed):
    """Same generic seeded readout as blind Qwen compositions, no labels."""
    identifier(id);source=_source(kernel,transport,count)
    output=Path(output)
    if output.exists():raise ContractError("Olmicro candidate exists")
    output.mkdir(parents=True,exist_ok=False)
    try:
        tensors=_seeded(count,source["feature_width"],seed)
        save_file(tensors,str(output/"adapter.safetensors"),metadata={"contract":CONTRACT})
        manifest={"contract":CONTRACT,"id":id,"source":source,"output_width":count,
                  "seed":seed,"status":"EXPERIMENTAL_UNKNOWN_COMPETENCE","threshold":THRESHOLD,
                  "adapter_sha256":digest(output/"adapter.safetensors")}
        _write(output/"manifest.json",{"manifest":manifest,"sha256":_hash(manifest)})
        return manifest
    except BaseException:
        import shutil
        shutil.rmtree(output);raise

class OlmicroPortCore:
    def __init__(self,kernel,transport,root):
        self._kernel=kernel;self._transport=transport;self.root=Path(root)
        e=json.loads((self.root/"manifest.json").read_text(encoding="utf-8"));m=e["manifest"]
        self.id=identifier(m["id"]);self.output_width=m["output_width"]
        source=_source(kernel,transport,self.output_width)
        if (_hash(m)!=e["sha256"] or m["contract"]!=CONTRACT or m["source"]!=source
            or m["status"]!="EXPERIMENTAL_UNKNOWN_COMPETENCE" or m["threshold"]!=THRESHOLD):
            raise ContractError("Olmicro candidate identity")
        self.m=m;self.artifact_sha256=e["sha256"];self.feature_width=source["feature_width"]
        t=self._read_adapter()
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})
        self._t={k:v.to(kernel.device) for k,v in t.items()}
        self.assert_live()

    def _read_adapter(self):
        path=self.root/"adapter.safetensors"
        if path.is_symlink() or not path.is_file() or path.stat().st_size>4*self.output_width*(self.feature_width+1)+65536 or digest(path)!=self.m["adapter_sha256"]:
            raise ContractError("Olmicro adapter integrity")
        t=load_file(str(path));expected=_seeded(self.output_width,self.feature_width,self.m["seed"])
        if set(t)!=set(expected) or any(v.dtype!=torch.float32 or not torch.equal(v,expected[k]) for k,v in t.items()):
            raise ContractError("Olmicro seeded adapter contract")
        return t

    def adapter_bytes(self):
        return 0 if self._t is None else sum(v.numel()*v.element_size() for v in self._t.values())

    def _check_adapter(self):
        if (self._t is None or any(v.device!=self._kernel.device or v.dtype!=torch.float32 for v in self._t.values())
            or _hash({k:v.tolist() for k,v in sorted(self._t.items())})!=self._tensor_sha):
            raise ContractError("Olmicro expert changed")

    def release_adapter(self):
        if self._t is not None:self._check_adapter()
        self._t=None

    def assert_live(self):
        self._transport.assert_live()
        if (_hash(self.m)!=self.artifact_sha256 or self.m["source"]!=_source(self._kernel,self._transport,self.output_width)
            or self.id!=self.m["id"] or self.output_width!=self.m["output_width"]):
            raise ContractError("Olmicro expert changed")
        if self._t is None:
            t=self._read_adapter()
            if _hash({k:v.tolist() for k,v in sorted(t.items())})!=self._tensor_sha:
                raise ContractError("Olmicro restored adapter identity")
            self._t={k:v.to(self._kernel.device) for k,v in t.items()}
        self._check_adapter();self._kernel.assert_live()

    def assert_admission(self,cooperation,session,count):
        identifier(session)
        if not isinstance(cooperation,Cooperation) or count!=self.output_width:
            raise ContractError("Olmicro experimental admission")
        self.assert_live();self._transport.assert_admission()
        if digest(self._kernel.material)!=MATERIAL_SHA:
            raise ContractError("Olmicro material changed")

    def _segments(self,payload):
        return [self._transport.represent(p) for p in unpack_ports(payload,self.output_width)]

    @torch.inference_mode()
    def features(self,payload):
        self.assert_live();parts=self._segments(payload);views=[]
        for tokens in parts:
            if tokens is None:
                views.extend((torch.zeros(self._kernel.config.hidden,device=self._kernel.device,dtype=torch.float32),
                              torch.zeros(self._kernel.config.hidden,device=self._kernel.device,dtype=torch.float32)))
            else:
                h=self._kernel.forward(torch.tensor([tokens],dtype=torch.long,device=self._kernel.device))[-1]
                views.extend((pool_latent(h,"token-l2-mean-v1"),pool_latent(h,"last-l2-v1")))
        return torch.cat(views)/math.sqrt(len(views)),any(p is not None for p in parts)

    @torch.inference_mode()
    def contribute(self,payload):
        h,valid=self.features(payload)
        if not valid:return (0.,)*self.output_width
        z=self._t["w"]@h+self._t["b"]
        if not torch.isfinite(z).all():raise ContractError("Olmicro nonfinite output")
        return tuple(float(x>THRESHOLD)-float(x< -THRESHOLD) for x in z.tolist())

    def named_buffer_requirements(self,payload):
        # Every representable segment starts with a fresh native state.
        bounds=[]
        for part in self._segments(payload):
            if part is not None:
                size=self._kernel.state_payload_bytes(len(part))
                bounds.extend([["Olmicro prospective state",size],["Olmicro state transition",size]])
        return {"device":str(self._kernel.device),"boundaries":bounds}

    def logical_workload(self,payload):
        lengths=[len(p) for p in self._segments(payload) if p is not None]
        if not lengths:return {"source":None,"segments":[],"blocks":0,"readout_macs":0}
        # blocks includes all five layers. Four are recurrence, not causal
        # pair attention. The workload ledger accounts for them separately.
        return {"source":MATERIAL_SHA,"segments":lengths,"blocks":DEPTH,
                "recurrent_blocks":DEPTH-1,"readout_macs":self.feature_width*self.output_width}
