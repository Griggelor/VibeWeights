"""Experimental token-attention intent readout; no token IDs or labels in inference."""
import math
import torch
from torch import nn
from .abi import ContractError


class NativeIntentAttention(nn.Module):
    def __init__(self, dim, *, width=32):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or
                type(width) is not int or not 1<=width<=128):
            raise ContractError('intent attention dimensions')
        self.dim=dim
        self.query=nn.Linear(dim,1,bias=False)
        self.network=nn.Sequential(nn.Linear(2*dim,width),nn.Tanh(),nn.Linear(width,1))
        self.register_buffer('threshold',torch.tensor(0.,dtype=torch.float32))

    def forward(self,prefix):
        if (not isinstance(prefix,torch.Tensor) or prefix.ndim!=3
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=256
                or prefix.shape[-1]!=self.dim or prefix.dtype!=torch.float32
                or prefix.device!=self.threshold.device or not torch.isfinite(prefix).all()):
            raise ContractError('intent attention prefix')
        z=prefix.detach().double()
        z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        weights=self.query(z).softmax(dim=1)
        pooled=(weights*z).sum(1)
        score=self.network(torch.cat((z[:,-1],pooled),dim=-1))[:,0]
        if not torch.isfinite(score).all():
            raise ContractError('intent attention score')
        return score

    @torch.no_grad()
    def calibrate(self,threshold):
        if type(threshold) not in (int,float) or not math.isfinite(threshold) or not -32<=threshold<=32:
            raise ContractError('intent attention threshold')
        self.threshold.fill_(threshold)
