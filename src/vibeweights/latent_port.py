"""Experimental explicit latent port for a frozen native decoder layer.

No semantic router or independent competence claim. The port is a trusted
local research boundary; source and target token alignment must already be
established by the caller. Original decoder parameters are never modified.
"""
from contextlib import contextmanager
import math
import torch
from torch import nn
from .abi import ContractError


class ResidualAdapter(nn.Module):
    """Trainable, zero-initialized low-rank source -> target residual map."""

    def __init__(self, source_dim, target_dim, rank, *, max_fraction=0.1):
        super().__init__()
        if (any(type(n) is not int or not 1<=n<=16384 for n in (source_dim,target_dim,rank))
                or rank>min(source_dim,target_dim)
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
                or not 0<max_fraction<=1):
            raise ContractError('latent adapter dimensions or gain')
        self.source_dim,self.target_dim,self.rank=source_dim,target_dim,rank
        self.max_fraction=float(max_fraction)
        self.down=nn.Linear(source_dim,rank,bias=False)
        self.up=nn.Linear(rank,target_dim,bias=False)
        nn.init.zeros_(self.up.weight)

    def _validate(self,source,target):
        if (not isinstance(source,torch.Tensor) or not isinstance(target,torch.Tensor)
                or source.ndim!=3 or target.ndim!=3 or source.shape[:2]!=target.shape[:2]
                or not 1<=source.shape[0]<=16 or not 1<=source.shape[1]<=4096
                or source.shape[-1]!=self.source_dim or target.shape[-1]!=self.target_dim
                or not source.is_floating_point() or not target.is_floating_point()
                or source.device!=target.device or source.device!=self.down.weight.device
                or not torch.isfinite(source).all() or not torch.isfinite(target).all()):
            raise ContractError('latent port tensor contract')

    def residual(self,source,target):
        self._validate(source,target)
        # Detach the source and reference magnitude, not the adapter weights:
        # only this module receives gradients in a local training step.
        delta=self.up(self.down(source.detach().to(self.down.weight.dtype))).float()
        if not torch.isfinite(delta).all():raise ContractError('nonfinite latent residual')
        # Bound each token's RMS correction relative to its target-state RMS.
        # Calculate the stable norm without a zero-gradient singularity.
        rms=torch.linalg.vector_norm(delta,dim=-1,keepdim=True)/math.sqrt(self.target_dim)
        ref=torch.linalg.vector_norm(target.detach().float(),dim=-1,keepdim=True)/math.sqrt(self.target_dim)
        cap=ref*self.max_fraction
        scale=torch.minimum(torch.ones_like(rms),cap/rms.clamp_min(1e-12))
        bounded=(delta*scale).to(target.dtype)
        if not torch.isfinite(bounded).all():raise ContractError('nonfinite bounded residual')
        return bounded

    def forward(self,source,target):
        return target+self.residual(source,target)


@contextmanager
def bind_residual_port(layer, *, adapter=None, source=None, observe=None,
                       enabled=True, max_calls=128):
    """Temporarily attach one read/write port to a single native decoder layer.

    source receives a detached copy of the pre-injection target state. A
    separate source callback may provide another aligned model's activations.
    Without it, this is a self-side connection, not external assimilation.
    Hooks are removed even on exception. Bounds cover calls/tensor shape,
    not arbitrary host callback execution time. Do not bind concurrently.
    """
    if (not isinstance(layer,nn.Module) or type(enabled) is not bool
            or type(max_calls) is not int or not 1<=max_calls<=4096
            or (adapter is not None and not isinstance(adapter,ResidualAdapter))
            or (source is not None and not callable(source))
            or (observe is not None and not callable(observe))
            or (source is not None and adapter is None)):
        raise ContractError('latent port configuration')
    trace={'calls':0,'writes':0}
    def hook(_layer,_args,output):
        if trace['calls']>=max_calls:raise ContractError('latent port call budget')
        trace['calls']+=1
        h=output[0] if isinstance(output,tuple) and output else output
        if (not isinstance(h,torch.Tensor) or h.ndim!=3 or not h.is_floating_point()
                or not 1<=h.shape[0]<=16 or not 1<=h.shape[1]<=4096
                or not 1<=h.shape[2]<=16384 or not torch.isfinite(h).all()):
            raise ContractError('native decoder residual contract')
        if observe is not None:observe(h.detach().clone())
        if not enabled or adapter is None:return None
        src=h.detach() if source is None else source(h.detach().clone())
        changed=adapter(src,h)
        if not torch.isfinite(changed).all():raise ContractError('nonfinite latent injection')
        trace['writes']+=1
        return (changed,*output[1:]) if isinstance(output,tuple) else changed
    handle=layer.register_forward_hook(hook)
    try:yield trace
    finally:handle.remove()
