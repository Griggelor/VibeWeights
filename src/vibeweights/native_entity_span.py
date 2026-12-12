"""Local single-entity span localization and frozen whole-span diagnostics.

Learn a span from native prefix states independently of identity. This is
not a general entity recognizer: caller must supply an already relevant
single-entity query. No token IDs, textual lookup or entity labels in forward.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .native_span_association import NativeSpanAssociation


class NativeEntitySpanLocator(nn.Module):
    def __init__(self,dim,*,width=32,max_span=8,neighbors=True):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int or not 1<=width<=128
                or type(max_span) is not int or not 1<=max_span<=8 or type(neighbors) is not bool):
            raise ContractError('entity span dimensions')
        self.dim,self.max_span,self.neighbors=dim,max_span,neighbors
        self.network=nn.Sequential(nn.Linear(5*dim+1,width),nn.Tanh(),nn.Linear(width,1))

    def forward(self,prefix):
        if (not isinstance(prefix,torch.Tensor) or prefix.ndim!=3 or prefix.dtype!=torch.float32
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=256
                or prefix.shape[-1]!=self.dim or prefix.device!=self.network[0].weight.device
                or not torch.isfinite(prefix).all()):
            raise ContractError('entity span prefix')
        z=prefix.detach().double()
        z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        b,n,d=z.shape
        pad=torch.cat((z.new_zeros(b,1,d),z,z.new_zeros(b,1,d)),dim=1)
        features=[];bounds=[]
        for k in range(1,min(self.max_span,n)+1):
            w=z.unfold(1,k,1)
            count=n-k+1
            left=pad[:,:count];right=pad[:,k+1:k+1+count]
            if not self.neighbors:left,right=torch.zeros_like(left),torch.zeros_like(right)
            length=z.new_full((b,count,1),k/self.max_span)
            features.append(torch.cat((w[...,0],w.mean(-1),w[...,-1],left,right,length),dim=-1))
            bounds.extend((i,i+k) for i in range(count))
        scores=self.network(torch.cat(features,dim=1))[:,:,0]
        if not torch.isfinite(scores).all():raise ContractError('entity span scores')
        return scores,bounds


@torch.no_grad()
def whole_span_scores(bank,prefix,span):
    """Diagnostic: score one complete span with unchanged frozen key weights."""
    if (type(bank) is not NativeSpanAssociation or bank.training
            or any(p.requires_grad for p in bank.parameters()) or not isinstance(prefix,torch.Tensor)
            or prefix.ndim!=3 or prefix.shape[0]!=1 or type(span) is not tuple
            or len(span)!=2 or any(type(i) is not int for i in span)):
        raise ContractError('whole span bank')
    scores,bounds=bank.windows(prefix)
    if span not in bounds:raise ContractError('whole span interval')
    return scores[0,bounds.index(span)]


def span_posterior(scores,threshold,margin):
    """Same rejection arithmetic as the original bank, for one selected span."""
    if (not isinstance(scores,torch.Tensor) or scores.ndim!=1 or scores.dtype!=torch.float32
            or not 2<=scores.numel()<=64 or not torch.isfinite(scores).all()
            or type(threshold) not in (int,float) or not math.isfinite(threshold) or not -32<=threshold<=32
            or type(margin) not in (int,float) or not math.isfinite(margin) or not 0<=margin<=24):
        raise ContractError('whole span rejection')
    top=scores.topk(2).values
    unknown=torch.maximum(scores.new_tensor(threshold),top[1]+margin)+1e-6
    return torch.cat((scores,unknown.reshape(1))).softmax(-1)
