"""Local trainable associative key/value memory over native token states.

Keys recognize an entity from a whole prefix, not a supplied entity ID.
Slot labels are training-only. The last slot is an explicit learned
abstention class, with no associated residual. No text lookup or router.
"""
import math
import torch
from torch import nn
from .abi import ContractError

class NativeAssociation(nn.Module):
    def __init__(self,dim,slots,*,width=64,max_fraction=.25):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(slots) is not int or not 2<=slots<=64
                or type(width) is not int or not 1<=width<=256 or type(max_fraction) not in (int,float)
                or not math.isfinite(max_fraction) or not 0<max_fraction<=1):
            raise ContractError('association dimensions')
        self.dim,self.slots,self.width,self.max_fraction=dim,slots,width,float(max_fraction)
        self.project=nn.Linear(dim,width,bias=False)
        self.keys=nn.Parameter(torch.randn(slots,width)*.1)
        self.bias=nn.Parameter(torch.zeros(slots))
        self.unknown_bias=nn.Parameter(torch.zeros(()))
        self.values=nn.Parameter(torch.zeros(slots,dim))

    def scores(self,prefix):
        if (not isinstance(prefix,torch.Tensor) or prefix.ndim!=3 or prefix.shape[-1]!=self.dim
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=256
                or prefix.dtype!=torch.float32 or prefix.device!=self.keys.device
                or not torch.isfinite(prefix).all()):
            raise ContractError('association prefix')
        z=prefix.detach().double()
        z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        token=torch.nn.functional.normalize(self.project(z),dim=-1,eps=1e-8)
        keys=torch.nn.functional.normalize(self.keys,dim=-1,eps=1e-8)
        # Each local key may respond at any causal token position. Max
        # over tokens, not global expert selection or an entity dictionary.
        known=(12.*(token@keys.T)).amax(dim=1)+self.bias
        # Unknown threshold is learned from held-out-style practice names.
        unknown=self.unknown_bias.expand(prefix.shape[0],1)
        result=torch.cat((known,unknown),dim=-1)
        if not torch.isfinite(result).all():raise ContractError('association scores')
        return result

    def residual(self,posterior,target,*,first_position):
        if (not isinstance(target,torch.Tensor) or target.ndim!=3 or target.shape[-1]!=self.dim
                or not 1<=target.shape[0]<=32 or not 1<=target.shape[1]<=256
                or target.dtype!=torch.float32 or target.device!=self.values.device
                or not torch.isfinite(target).all() or not isinstance(posterior,torch.Tensor)
                or posterior.shape!=(target.shape[0],self.slots+1) or posterior.dtype!=torch.float32
                or posterior.device!=target.device or not torch.isfinite(posterior).all()
                or (posterior<0).any() or not torch.allclose(posterior.sum(-1),torch.ones_like(posterior[:,0]),atol=1e-5)
                or type(first_position) is not int or not 0<=first_position<target.shape[1]):
            raise ContractError('association residual')
        # Local abstention: no contribution when unknown is the largest
        # posterior. Continuous mixture among known slots otherwise.
        active=posterior.argmax(-1)!=self.slots
        d=(posterior[:,:self.slots]@self.values)*active[:,None]
        delta=d[:,None,:].expand_as(target)
        cap=target.detach().double().norm(dim=-1,keepdim=True)*self.max_fraction
        scale=torch.minimum(torch.ones_like(cap),cap/delta.double().norm(dim=-1,keepdim=True).clamp_min(1e-12))
        mask=torch.arange(target.shape[1],device=target.device)>=first_position
        out=(delta.double()*scale).float()*mask[None,:,None]
        if not torch.isfinite(out).all():raise ContractError('association nonfinite')
        return out

    def freeze_keys(self):
        for p in (self.keys,self.bias,self.unknown_bias,*self.project.parameters()):p.requires_grad_(False)
        return self
