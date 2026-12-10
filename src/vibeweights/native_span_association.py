"""Local native span association with independent open-set calibration.

The caller supplies actual causal prefix states, never an entity ID at
inference. Explicit span/slot supervision is confined to practice.
"""
import math
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .native_association import NativeAssociation

class NativeSpanAssociation(nn.Module):
    def __init__(self,dim,slots,*,width=64,max_span=8,max_fraction=.25):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(slots) is not int or not 2<=slots<=64
                or type(width) is not int or not 1<=width<=256 or type(max_span) is not int or not 1<=max_span<=8
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction) or not 0<max_fraction<=1):
            raise ContractError('span association dimensions')
        self.dim,self.slots,self.width,self.max_span=dim,slots,width,max_span
        self.max_fraction=float(max_fraction)
        self.project=nn.Linear(3*dim,width,bias=False)
        self.keys=nn.Parameter(torch.randn(slots,width)*.1)
        self.bias=nn.Parameter(torch.full((slots,),-2.))
        self.values=nn.Parameter(torch.zeros(slots,dim))
        self.register_buffer('threshold',torch.tensor(0.,dtype=torch.float32))
        self.register_buffer('margin',torch.tensor(0.,dtype=torch.float32))

    def windows(self,prefix):
        if (not isinstance(prefix,torch.Tensor) or prefix.ndim!=3 or prefix.shape[-1]!=self.dim
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=256
                or prefix.dtype!=torch.float32 or prefix.device!=self.keys.device or not torch.isfinite(prefix).all()):
            raise ContractError('span prefix')
        z=prefix.detach().double()
        z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        # First, mean and last state retain order and multi-token evidence.
        # All windows lie within the given causal prefix.
        features=[];bounds=[]
        n=z.shape[1]
        for k in range(1,min(self.max_span,n)+1):
            w=z.unfold(1,k,1)
            features.append(torch.cat((w[...,0],w.mean(-1),w[...,-1]),dim=-1))
            bounds.extend((i,i+k) for i in range(n-k+1))
        x=torch.cat(features,dim=1)
        p=F.normalize(self.project(x),dim=-1,eps=1e-8)
        keys=F.normalize(self.keys,dim=-1,eps=1e-8)
        scores=12.*(p@keys.T)+self.bias
        if not torch.isfinite(scores).all():raise ContractError('span scores')
        return scores,bounds

    def known_scores(self,prefix):
        return self.windows(prefix)[0].amax(dim=1)

    @torch.no_grad()
    def calibrate(self,threshold,margin):
        if (type(threshold) not in (int,float) or not math.isfinite(threshold) or not -32<=threshold<=32
                or type(margin) not in (int,float) or not math.isfinite(margin) or not 0<=margin<=24):
            raise ContractError('span calibration')
        self.threshold.fill_(threshold);self.margin.fill_(margin)

    def scores(self,prefix):
        known=self.known_scores(prefix)
        top=known.topk(2,dim=-1).values
        # Reject if absolute evidence or separation from another key fails.
        # A tiny offset makes equality fail closed, not a forced answer.
        unknown=torch.maximum(self.threshold.expand_as(top[:,0]),top[:,1]+self.margin)+1e-6
        return torch.cat((known,unknown[:,None]),dim=-1)

    def practice_loss(self,prefix,slot,span=None):
        if type(slot) is not int or not 0<=slot<=self.slots or prefix.shape[0]!=1:
            raise ContractError('span practice slot')
        windows,bounds=self.windows(prefix)
        s=windows[0];maxima=s.amax(0)
        if slot==self.slots:
            if span is not None:raise ContractError('unknown practice span')
            return F.softplus(2.+maxima).mean()
        if type(span) is not tuple or span not in bounds:raise ContractError('known practice span')
        positive=s[bounds.index(span)]
        other=torch.arange(self.slots,device=s.device)!=slot
        # All other keys are negatives on the SAME question form.
        negative=F.softplus(2.+maxima[other]).mean()
        # Suppress the correct key on windows outside the labelled entity.
        outside=[i for i,(l,h) in enumerate(bounds) if h<=span[0] or l>=span[1]]
        off=F.softplus(2.+s[outside,slot].max()) if outside else s.new_zeros(())
        return F.softplus(2.-positive[slot])+negative+off+F.cross_entropy(
            positive[None,:],torch.tensor([slot],device=s.device))

    def residual(self,posterior,target,*,first_position):
        # Reuse the identical bounded value transport contract from dev315.
        return NativeAssociation.residual(self,posterior,target,first_position=first_position)

    def freeze_keys(self):
        for p in (self.keys,self.bias,*self.project.parameters()):p.requires_grad_(False)
        return self
