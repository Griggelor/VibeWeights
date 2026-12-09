"""Learned local veto for frozen native span addresses.

A winning span is obtained from the frozen bank itself. The verifier
may reject an existing unique address, never recruit a new one, redirect
to another slot, resolve a collision, or override domain relevance.
No literal names, token IDs or answer labels enter inference.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .native_span_association import NativeSpanAssociation
from .contextual_memory_renderer import compose_memory

@torch.no_grad()
def candidate_features(bank,prefix):
    if (type(bank) is not NativeSpanAssociation or bank.training
            or any(p.requires_grad for p in bank.parameters())):
        raise ContractError('frozen boundary bank')
    scores,bounds=bank.windows(prefix)
    b,n,d=prefix.shape
    candidate=scores.amax(1).argmax(-1)
    win=scores.gather(2,candidate[:,None,None].expand(b,scores.shape[1],1))[:,:,0].argmax(1)
    normalized=prefix.detach().double()
    normalized=(normalized/normalized.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
    features=[];spans=[]
    for row,i in enumerate(win.tolist()):
        lo,hi=bounds[i];spans.append((lo,hi))
        def state(j):
            return normalized[row,j] if 0<=j<n else normalized.new_zeros(d)
        features.append(torch.cat((state(lo),state(hi-1),state(lo-1),state(hi),state(hi+1))))
    return candidate,torch.stack(features),spans

class NativeBoundaryVerifier(nn.Module):
    def __init__(self,dim,*,width=32,neighbors=True):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int
                or not 1<=width<=128 or type(neighbors) is not bool):
            raise ContractError('boundary verifier dimensions')
        self.dim=dim;self.neighbors=neighbors
        self.network=nn.Sequential(nn.Linear(5*dim,width),nn.Tanh(),nn.Linear(width,1))
        self.register_buffer('threshold',torch.tensor(0.,dtype=torch.float32))

    def forward(self,features):
        if (not isinstance(features,torch.Tensor) or features.ndim!=2
                or not 1<=features.shape[0]<=256 or features.shape[1]!=5*self.dim
                or features.dtype!=torch.float32 or features.device!=self.threshold.device
                or not torch.isfinite(features).all()):
            raise ContractError('boundary features')
        x=features.detach()
        if not self.neighbors:x=torch.cat((x[:,:2*self.dim],torch.zeros_like(x[:,2*self.dim:])),dim=-1)
        result=self.network(x)[:,0]
        if not torch.isfinite(result).all():raise ContractError('boundary score')
        return result

    @torch.no_grad()
    def calibrate(self,t):
        if type(t) not in (int,float) or not math.isfinite(t) or not -32<=t<=32:
            raise ContractError('boundary threshold')
        self.threshold.fill_(t)

    @torch.no_grad()
    def veto(self,extension,prefix,route,slot):
        if self.training or any(p.requires_grad for p in self.parameters()):
            raise ContractError('frozen boundary verifier')
        reject=torch.zeros_like(route,dtype=torch.bool)
        for bank,code,offset in ((extension.parent,1,0),(extension.addition,2,extension.parent.slots)):
            selected=route==code
            if not selected.any():continue
            candidate,x,_=candidate_features(bank,prefix)
            if not torch.equal(candidate[selected]+offset,slot[selected]):
                raise ContractError('boundary candidate differs')
            reject|=selected&(self(x)<self.threshold)
        return reject

def compose_verified_memory(extension,unknown,source,target,*,prompt_len,verifier=None):
    d,route,slot,relevant=compose_memory(extension,unknown,source,target,prompt_len=prompt_len)
    if verifier is None:return d,route,slot,relevant
    if type(verifier) is not NativeBoundaryVerifier or verifier.dim!=extension.dim:
        raise ContractError('boundary binding')
    reject=verifier.veto(extension,source,route,slot)&relevant
    if not reject.any():return d,route,slot,relevant
    # A rejected unique address receives the existing learned unknown
    # residual. Original collisions remain collisions, not unknowns.
    value=unknown.unknown_value.detach().double().reshape(1,1,-1)
    cap=target.detach().double().norm(dim=-1,keepdim=True)*extension.max_fraction
    scale=torch.minimum(torch.ones_like(cap),cap/value.norm(dim=-1,keepdim=True).clamp_min(1e-12))
    mask=torch.arange(target.shape[1],device=target.device)>=prompt_len-1
    abstention=(value*scale).float()*mask[None,:,None]
    return (torch.where(reject[:,None,None],abstention,d),
            torch.where(reject,torch.zeros_like(route),route),
            torch.where(reject,torch.full_like(slot,extension.slots),slot),relevant)
