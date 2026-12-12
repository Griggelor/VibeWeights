"""Local domain-conditioned abstention rendering over frozen associative memory.

The learned domain gate is distinct from the learned entity address. Only
a relevant query with an unknown address receives the new residual. No
text parsing, host-supplied entity ID or forced answer token at inference.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .native_span_association import NativeSpanAssociation


class NativeDomainGate(nn.Module):
    def __init__(self,dim,*,width=32):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int or not 1<=width<=128):
            raise ContractError('domain gate dimensions')
        self.dim=dim
        self.network=nn.Sequential(nn.Linear(2*dim,width),nn.Tanh(),nn.Linear(width,1))
        self.register_buffer('threshold',torch.tensor(0.,dtype=torch.float32))

    def forward(self,prefix):
        if (not isinstance(prefix,torch.Tensor) or prefix.ndim!=3
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=256
                or prefix.shape[-1]!=self.dim or prefix.dtype!=torch.float32
                or prefix.device!=self.threshold.device or not torch.isfinite(prefix).all()):
            raise ContractError('domain gate prefix')
        z=prefix.detach().double()
        z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        score=self.network(torch.cat((z[:,-1],z.mean(1)),dim=-1))[:,0]
        if not torch.isfinite(score).all():raise ContractError('domain gate score')
        return score

    @torch.no_grad()
    def calibrate(self,threshold):
        if type(threshold) not in (int,float) or not math.isfinite(threshold) or not -32<=threshold<=32:
            raise ContractError('domain gate threshold')
        self.threshold.fill_(threshold)


class NativeUnknownRenderer(nn.Module):
    def __init__(self,gate,*,max_fraction=.25):
        super().__init__()
        if (type(gate) is not NativeDomainGate or gate.training or any(p.requires_grad for p in gate.parameters())
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction) or not 0<max_fraction<=1):
            raise ContractError('unknown renderer frozen gate')
        self.gate=gate;self.dim=gate.dim;self.max_fraction=float(max_fraction)
        self.unknown_value=nn.Parameter(gate.threshold.new_zeros(self.dim))

    def forward(self,prior,source,target,*,prompt_len,enable_unknown=True):
        if (type(prior) is not NativeSpanAssociation or prior.training
                or any(p.requires_grad for p in prior.parameters()) or prior.dim!=self.dim
                or prior.max_fraction!=self.max_fraction or self.gate.training
                or any(p.requires_grad for p in self.gate.parameters())
                or type(enable_unknown) is not bool or not isinstance(target,torch.Tensor)
                or target.ndim!=3 or target.shape[-1]!=self.dim
                or type(prompt_len) is not int or not 1<=prompt_len<=target.shape[1]
                or not isinstance(source,torch.Tensor) or source.ndim!=3 or source.shape[:2]!=(target.shape[0],prompt_len)):
            raise ContractError('unknown renderer binding')
        with torch.no_grad():
            p=prior.scores(source).softmax(-1)
            score=self.gate(target[:,:prompt_len])
            domain=score>=self.gate.threshold
            unknown=p.argmax(-1)==prior.slots
        # The known contribution uses exactly the frozen parent's arithmetic.
        old=prior.residual(p,target,first_position=prompt_len-1)
        if not enable_unknown:
            return old*domain[:,None,None],p,score,domain
        cap=target.detach().double().norm(dim=-1,keepdim=True)*self.max_fraction
        value=self.unknown_value.double().reshape(1,1,-1)
        scale=torch.minimum(torch.ones_like(cap),cap/value.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        mask=torch.arange(target.shape[1],device=target.device)>=prompt_len-1
        new=(value*scale).float()*mask[None,:,None]
        new=new*(domain&unknown)[:,None,None]
        delta=old*domain[:,None,None]+new
        if not torch.isfinite(delta).all():raise ContractError('unknown renderer nonfinite')
        return delta,p,score,domain
