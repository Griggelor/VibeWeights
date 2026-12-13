"""Bounded native language generation on an explicit frozen decoder.

Research-only host binding, no model loading, training, semantic selection
or admission. All CachedNativeGenerator instances on the same model share one lease.
Do not call the underlying model concurrently outside this trusted boundary.
"""
from threading import Lock
from weakref import WeakKeyDictionary
import torch
from torch import nn
from .abi import ContractError
from .causal_instruction import CausalInstructionAdapter,MAX_PREFIX
from .causal_session import CausalAdapterSession

# Weak keys avoid retaining a released native model just to keep its lease.
# This is a technical concurrency guard, not a cognitive router.
_model_leases=WeakKeyDictionary()
_lease_registry_lock=Lock()

def _model_lease(model):
    with _lease_registry_lock:
        lease=_model_leases.get(model)
        if lease is None:
            lease=Lock();_model_leases[model]=lease
        return lease

def _hidden(out, dtype=torch.float32):
    h=out[0] if isinstance(out,tuple) and out else out
    if not isinstance(h,torch.Tensor) or h.ndim!=3 or h.dtype!=dtype:
        raise ContractError('native cached hidden ABI')
    return h

def _native_residual(h, delta, max_fraction):
    """Explicit FP32 adapter to BF16 boundary; fail closed on rounded cap violation."""
    if h.dtype==torch.float32:
        return h+delta
    if (h.dtype!=torch.bfloat16 or delta.dtype!=torch.float32
            or h.shape!=delta.shape or h.device!=delta.device):
        raise ContractError('native residual precision ABI')
    y=torch.where(delta==0,h,(h.float()+delta).to(h.dtype))
    actual=(y.double()-h.double()).norm(dim=-1)
    cap=h.double().norm(dim=-1)*max_fraction
    if not torch.isfinite(y).all() or (actual>cap+1e-12).any():
        raise ContractError('realized BF16 residual exceeds bound')
    return y


def _residual_observation(h, delta, y, fraction, offset):
    """Detached per-token physical observation. No control or selection."""
    native=h.double()
    requested=delta.double()
    actual=y.double()-native
    hn=native.norm(dim=-1)
    dn=requested.norm(dim=-1)
    an=actual.norm(dim=-1)
    rn=(actual-requested).norm(dim=-1)
    changed=(actual!=0).sum(dim=-1)
    suppressed=((requested!=0)&(actual==0)).sum(dim=-1)
    requested_nonzero=(requested!=0).sum(dim=-1)
    def numbers(t):
        return t.detach().cpu().tolist()
    return dict(offset=offset,shape=list(h.shape),max_fraction=fraction,
        target_norm=numbers(hn),requested_norm=numbers(dn),realized_norm=numbers(an),
        rounding_error_norm=numbers(rn),changed_components=numbers(changed),
        suppressed_components=numbers(suppressed),requested_nonzero_components=numbers(requested_nonzero))


class CachedNativeGenerator:
    def __init__(self,model,*,source_layer,target_layer,vocab_size,eos_ids,
                 adapter=None,mode='midpoint',prefix_limit=MAX_PREFIX,
                 native_dtype=torch.float32,logits_dtype=torch.float32,execution='cached'):
        layers=getattr(getattr(model,'model',None),'layers',None)
        if (not isinstance(model,nn.Module) or model.training
                or native_dtype not in (torch.float32,torch.bfloat16)
                or logits_dtype not in (torch.float32,native_dtype)
                or any(p.requires_grad or p.dtype!=native_dtype for p in model.parameters())
                or not isinstance(layers,nn.ModuleList)
                or type(source_layer) is not int or type(target_layer) is not int
                or not 0<=source_layer<target_layer<len(layers)
                or type(vocab_size) is not int or not 2<=vocab_size<=300000
                or type(eos_ids) is not tuple or not eos_ids
                or any(type(t) is not int or not 0<=t<vocab_size for t in eos_ids)
                or type(prefix_limit) is not int or not 2<=prefix_limit<=MAX_PREFIX
                or mode not in ('midpoint','self','shuffle')
                or execution not in ('cached','full-prefix')
                or (adapter is not None and type(adapter) is not CausalInstructionAdapter)):
            raise ContractError('cached generator configuration')
        params=tuple(model.parameters())
        if not params or any(p.device!=params[0].device for p in params):
            raise ContractError('cached generator single device required')
        self._device=params[0].device
        self._native_dtype=native_dtype;self._logits_dtype=logits_dtype
        if adapter is not None:
            if adapter.query.weight.device!=self._device:raise ContractError('adapter device')
            CausalAdapterSession(adapter).close()
        self._model=model;self._layers=layers;self._source=source_layer;self._target=target_layer
        self._vocab=vocab_size;self._eos=frozenset(eos_ids);self._adapter=adapter
        self._mode=mode;self._limit=prefix_limit;self._lock=_model_lease(model)
        self._execution=execution

    def __call__(self,tokens,output_limit):
        return self.generate(tokens,output_limit)[0]

    @torch.no_grad()
    def generate(self,tokens,output_limit,*,observe=None,observe_residual=None):
        """Return (generated token tuple, total processed-input count).

        Full-prefix is an explicitly selected reference strategy, not an
        automatic fallback. Cached remains the default.

        Observer receives detached copies of native logits. Optional residual
        observer receives detached scalar records after the native forward;
        it requires an explicitly supplied adapter. No partial
        answer is returned on failures. Hooks and caches always released.
        """
        if (type(tokens) is not tuple or not tokens
                or any(type(t) is not int or not 0<=t<self._vocab for t in tokens)
                or type(output_limit) is not int or not 1<=output_limit<=self._limit
                or len(tokens)+output_limit-1>self._limit
                or (observe is not None and not callable(observe))
                or (observe_residual is not None and (not callable(observe_residual) or self._adapter is None))):
            raise ContractError('cached generator token budget')
        if not self._lock.acquire(blocking=False):raise ContractError('cached generator busy')
        handles=[];session=None;past=None
        try:
            model=self._model
            if (model.training or getattr(model.model,'layers',None) is not self._layers
                    or any(p.requires_grad or p.dtype!=self._native_dtype or p.device!=self._device for p in model.parameters())):
                raise ContractError('native frozen binding changed')
            full_prefix=self._execution=='full-prefix'
            session=None if self._adapter is None or full_prefix else CausalAdapterSession(self._adapter)
            if self._adapter is not None and full_prefix:
                CausalAdapterSession(self._adapter).close()
            local_versions=() if self._adapter is None else tuple((id(p),p._version) for p in self._adapter.parameters())
            state={};offset=0;processed=0;calls=[0,0];tail=[]
            def read(_m,_args,out):
                calls[0]+=1;state['source']=_hidden(out,self._native_dtype).detach().float()
            def write(_m,_args,out):
                calls[1]+=1;h=_hidden(out,self._native_dtype)
                s=h.detach().float() if self._mode=='self' else state['source']
                if self._mode=='shuffle':s=s.roll(31,dims=-1)
                d=self._adapter(s,h.float()) if full_prefix else session.step(s,h.float(),offset=offset)
                y=_native_residual(h,d,self._adapter.max_fraction)
                if observe_residual is not None:
                    state['residual_observation']=_residual_observation(h,d,y,self._adapter.max_fraction,offset)
                return (y,*out[1:]) if isinstance(out,tuple) else y
            if self._adapter is not None:
                handles.append(self._layers[self._source].register_forward_hook(read))
                handles.append(self._layers[self._target].register_forward_hook(write))
            chunk=tokens
            for _ in range(output_limit):
                if full_prefix:
                    chunk=tokens+tuple(tail)
                    offset=0
                if self._adapter is not None and full_prefix:
                    a=self._adapter
                    if a.training or any(p.requires_grad or p.dtype!=torch.float32 for p in a.parameters()) or tuple((id(p),p._version) for p in a.parameters())!=local_versions:
                        raise ContractError('native full-prefix adapter changed')
                x=torch.tensor([chunk],dtype=torch.long,device=self._device)
                n=offset+len(chunk)
                out=model(input_ids=x,attention_mask=torch.ones((1,n),dtype=torch.long,device=self._device),
                    past_key_values=past,use_cache=not full_prefix)
                processed+=len(chunk)
                if full_prefix:
                    if getattr(out,'past_key_values',None) is not None:
                        raise ContractError('native full-prefix unexpected cache')
                else:
                    past=out.past_key_values
                    if past is None or not callable(getattr(past,'get_seq_length',None)) or past.get_seq_length()!=n:
                        raise ContractError('native cache stream length')
                if self._adapter is not None and (calls!=[len(tail)+1]*2 or (session is not None and session.tokens!=n)):
                    raise ContractError('native adapter stream binding')
                logits=out.logits
                if (not isinstance(logits,torch.Tensor) or logits.shape!=(1,len(chunk),self._vocab)
                        or logits.dtype!=self._logits_dtype or not torch.isfinite(logits[0,-1]).all()):
                    raise ContractError('native cached logit ABI')
                scores=logits[0,-1].float()
                token=int(scores.argmax());tail.append(token);offset=n
                if observe is not None:observe(scores.detach().clone())
                if observe_residual is not None:
                    observe_residual(state.pop('residual_observation'))
                if token in self._eos:break
                chunk=(token,)
            return tuple(tail),processed
        finally:
            for h in handles:h.remove()
            if session is not None:session.close()
            past=None
            self._lock.release()
