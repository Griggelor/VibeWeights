"""Generic causal prefix residual adapter for forced competence qualification.

No activation policy, task classifier or production admission. The caller
must supply aligned causal native states. The frozen backbone is external.
"""
import math
import torch
from torch import nn
from .abi import ContractError

MAX_PREFIX=256

class CausalInstructionAdapter(nn.Module):
    def __init__(self,dim,*,width=64,max_fraction=.25):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int or not 1<=width<=256
            or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
            or not 0<max_fraction<=1):
            raise ContractError('causal adapter dimensions')
        self.dim,self.width,self.max_fraction=dim,width,float(max_fraction)
        self.query=nn.Linear(dim,width,bias=False)
        self.key=nn.Linear(dim,width,bias=False)
        self.value=nn.Linear(dim,width,bias=False)
        self.instruction=nn.Parameter(torch.zeros(width))
        self.mix=nn.Linear(2*width,width)
        self.output=nn.Linear(width,dim,bias=False)
        nn.init.zeros_(self.output.weight)

    def forward(self,source,target):
        if (not isinstance(source,torch.Tensor) or not isinstance(target,torch.Tensor)
            or source.shape!=target.shape or source.ndim!=3 or source.shape[-1]!=self.dim
            or not 1<=source.shape[0]<=8 or not 1<=source.shape[1]<=MAX_PREFIX
            or source.dtype!=torch.float32 or target.dtype!=torch.float32
            or source.device!=target.device or source.device!=self.query.weight.device
            or not torch.isfinite(source).all() or not torch.isfinite(target).all()):
            raise ContractError('causal adapter state contract')
        def normalize(x):
            z=x.detach().double()
            return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        src=normalize(source);cur=normalize(target)
        q=self.query(cur);k=self.key(src);v=self.value(src)
        n=source.shape[1];mask=torch.ones((n,n),dtype=torch.bool,device=source.device).tril()
        scores=(q@k.transpose(-1,-2))/math.sqrt(self.width)
        attn=scores.masked_fill(~mask,float('-inf')).softmax(-1)
        context=attn@v
        h=torch.tanh(self.mix(torch.cat((q,context+self.instruction),-1)))
        delta=self.output(h)
        # Stable physical per-token bound; cap is not a relevance rule.
        cap=target.detach().double().norm(dim=-1,keepdim=True)*self.max_fraction
        scale=torch.minimum(torch.ones_like(cap),cap/delta.double().norm(dim=-1,keepdim=True).clamp_min(1e-12))
        d=(delta.double()*scale).float()
        if not torch.isfinite(d).all():raise ContractError('causal adapter nonfinite')
        return d
