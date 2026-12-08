"""Inference-only, per-generation causal projection cache.

No shared global state, no model weights updated, no production admission.
Caller binds an ordered native stream and owns its lifecycle.
"""
import math
import torch
from .abi import ContractError
from .causal_instruction import CausalInstructionAdapter,MAX_PREFIX

class CausalAdapterSession:
    def __init__(self,adapter):
        if (type(adapter) is not CausalInstructionAdapter or adapter.training
                or any(p.requires_grad or p.dtype!=torch.float32 for p in adapter.parameters())):
            raise ContractError('causal session requires frozen eval adapter')
        self.adapter=adapter
        self._versions=tuple((id(p),p._version) for p in adapter.parameters())
        self._key=None;self._value=None;self._batch=None
        self.tokens=0;self.closed=False

    def close(self):
        self._key=None;self._value=None;self._batch=None
        self.closed=True

    @torch.no_grad()
    def step(self,source,target,*,offset):
        try:return self._step(source,target,offset)
        except BaseException:
            self.close()
            raise

    def _step(self,source,target,offset):
        a=self.adapter
        if (self.closed or a.training or tuple((id(p),p._version) for p in a.parameters())!=self._versions
                or any(p.requires_grad for p in a.parameters()) or type(offset) is not int or offset!=self.tokens):
            raise ContractError('causal session stream binding')
        if (not isinstance(source,torch.Tensor) or not isinstance(target,torch.Tensor)
                or source.shape!=target.shape or source.ndim!=3 or source.shape[-1]!=a.dim
                or not 1<=source.shape[0]<=8 or not 1<=source.shape[1]<=MAX_PREFIX-self.tokens
                or source.dtype!=torch.float32 or target.dtype!=torch.float32
                or source.device!=target.device or source.device!=a.query.weight.device
                or (self._batch is not None and source.shape[0]!=self._batch)
                or not torch.isfinite(source).all() or not torch.isfinite(target).all()):
            raise ContractError('causal session state contract')
        def normalize(x):
            z=x.detach().double()
            return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        src=normalize(source);cur=normalize(target)
        q=a.query(cur);newk=a.key(src);newv=a.value(src)
        k=newk if self._key is None else torch.cat((self._key,newk),dim=1)
        v=newv if self._value is None else torch.cat((self._value,newv),dim=1)
        n=source.shape[1];total=offset+n
        mask=torch.arange(total,device=source.device)[None,:]<=torch.arange(offset,total,device=source.device)[:,None]
        scores=(q@k.transpose(-1,-2))/math.sqrt(a.width)
        attn=scores.masked_fill(~mask,float('-inf')).softmax(-1)
        h=torch.tanh(a.mix(torch.cat((q,attn@v+a.instruction),-1)))
        delta=a.output(h)
        cap=target.detach().double().norm(dim=-1,keepdim=True)*a.max_fraction
        scale=torch.minimum(torch.ones_like(cap),cap/delta.double().norm(dim=-1,keepdim=True).clamp_min(1e-12))
        d=(delta.double()*scale).float()
        if not torch.isfinite(d).all():raise ContractError('causal session nonfinite')
        self._key=k.detach();self._value=v.detach();self.tokens=total;self._batch=source.shape[0]
        return d
