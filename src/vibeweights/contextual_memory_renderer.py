"""Compose frozen local memory blocks and learn a bounded native renderer.

All content is supplied by the existing learned latent address and values.
No answer token IDs, external slot IDs, or text enter the renderer.
Only one aggregate bounded residual is injected; no global expert router.
"""
import torch
from torch import nn
from .abi import ContractError
from .local_association_extension import LocalAssociationExtension
from .native_unknown_renderer import NativeUnknownRenderer


class ContextualValueRenderer(nn.Module):
    def __init__(self,dim,*,width=32,contextual=True):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int
                or not 1<=width<=128 or type(contextual) is not bool):
            raise ContractError('contextual renderer dimensions')
        self.dim=dim;self.width=width;self.contextual=contextual
        self.mix=nn.Linear(2*dim,width)
        self.out=nn.Linear(width,dim,bias=False)
        nn.init.zeros_(self.out.weight)

    def forward(self,content,target,active,*,first_position,max_fraction):
        if (not isinstance(content,torch.Tensor) or not isinstance(target,torch.Tensor)
                or target.ndim!=3 or target.shape!=content.shape or target.shape[-1]!=self.dim
                or target.dtype!=torch.float32 or content.dtype!=torch.float32
                or target.device!=content.device or target.device!=self.mix.weight.device
                or not 1<=target.shape[0]<=32 or not 1<=target.shape[1]<=256
                or not torch.isfinite(content).all() or not torch.isfinite(target).all()
                or not isinstance(active,torch.Tensor) or active.dtype!=torch.bool
                or active.shape!=(target.shape[0],) or active.device!=target.device
                or type(first_position) is not int or not 0<=first_position<target.shape[1]
                or type(max_fraction) not in (int,float) or not 0<max_fraction<=1):
            raise ContractError('contextual rendering binding')
        def normalize(x):
            z=x.detach().double()
            return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        c=normalize(content);h=normalize(target) if self.contextual else torch.zeros_like(c)
        adjustment=self.out(torch.tanh(self.mix(torch.cat((c,h),dim=-1))))
        mask=(torch.arange(target.shape[1],device=target.device)>=first_position)[None,:,None]
        # Never supply content when the actual local memory contributes none.
        valid=active[:,None,None]&mask&(content.detach().abs().amax(-1,keepdim=True)>0)
        combined=content.detach().double()+adjustment.double()
        cap=target.detach().double().norm(dim=-1,keepdim=True)*max_fraction
        scale=torch.minimum(torch.ones_like(cap),cap/combined.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        corrected=(combined*scale).float()
        # Inactive rows remain bit-identical to the frozen composition.
        result=torch.where(valid,corrected,content)
        if not torch.isfinite(result).all():raise ContractError('contextual rendering nonfinite')
        return result


def compose_memory(extension,unknown,source,target,*,prompt_len,renderer=None):
    if (type(extension) is not LocalAssociationExtension or type(unknown) is not NativeUnknownRenderer
            or extension.training or unknown.training
            or any(p.requires_grad for p in extension.parameters())
            or any(p.requires_grad for p in unknown.parameters())
            or extension.dim!=unknown.dim or extension.max_fraction!=unknown.max_fraction
            or not isinstance(target,torch.Tensor) or target.ndim!=3
            or type(prompt_len) is not int or not 1<=prompt_len<=target.shape[1]
            or not isinstance(source,torch.Tensor) or source.ndim!=3
            or source.shape[:2]!=(target.shape[0],prompt_len)
            or (renderer is not None and (type(renderer) is not ContextualValueRenderer or renderer.dim!=extension.dim))):
        raise ContractError('frozen memory composition binding')
    with torch.no_grad():
        d,route,slot=extension.residual(source,target,first_position=prompt_len-1)
        score=unknown.gate(target[:,:prompt_len])
        relevant=score>=unknown.gate.threshold
        known=relevant&((route==1)|(route==2))
        d=d*known[:,None,None]
        # Exactly the existing dev320 unknown value and cap, but only
        # when both banks reject. A collision is not a known unknown.
        value=unknown.unknown_value.double().reshape(1,1,-1)
        cap=target.double().norm(dim=-1,keepdim=True)*extension.max_fraction
        scale=torch.minimum(torch.ones_like(cap),cap/value.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        mask=torch.arange(target.shape[1],device=target.device)>=prompt_len-1
        abstention=(value*scale).float()*mask[None,:,None]*(relevant&(route==0))[:,None,None]
    if renderer is not None:
        d=renderer(d,target,known,first_position=prompt_len-1,max_fraction=extension.max_fraction)
    result=d+abstention
    if not torch.isfinite(result).all():raise ContractError('memory composition nonfinite')
    return result,route,slot,relevant
