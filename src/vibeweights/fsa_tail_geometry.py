"""Exact FP64 derivative of explicit final RMSNorm + linear-head surrogate.
Not a derivative of rounded native BF16 operations.
"""
import torch
from vibeweights.fsa_reference import conditional_gram,kl

def rms_and_jacobian(base,directions,weight,eps):
    if base.ndim!=1 or directions.ndim!=2 or directions.shape[1]!=base.numel() or weight.shape!=base.shape or not 1<=len(directions)<=16 or not 0<eps<1:
        raise ValueError("bounded final-tail directions")
    z=base.double();d=directions.double();w=weight.double()
    if not all(bool(torch.isfinite(x).all()) for x in (z,d,w)):raise ValueError("finite tail material")
    s=torch.rsqrt(z.square().mean()+eps)
    h=z*s*w
    j=(d*s-z[None,:]*(d@z/z.numel())[:,None]*s**3)*w
    return h,j

def explicit_head(states,weight,bias=None,chunk=2048):
    if states.ndim!=2 or states.dtype!=torch.float64 or weight.ndim!=2 or states.shape[1]!=weight.shape[1] or not 1<=len(states)<=64 or not 1<=chunk<=4096:
        raise ValueError("bounded FP64 head projection")
    if bias is not None and bias.shape!=(weight.shape[0],):raise ValueError("head bias shape")
    result=torch.empty((len(states),weight.shape[0]),dtype=torch.float64)
    for i in range(0,len(weight),chunk):
        sl=slice(i,i+chunk)
        result[:,sl]=torch.nn.functional.linear(states,weight[sl].double(),None if bias is None else bias[sl].double())
    if not bool(torch.isfinite(result).all()):raise ValueError("finite logits")
    return result

def tail_geometry(base,directions,norm_weight,eps,head_weight,bias=None,chunk=2048):
    h,j=rms_and_jacobian(base,directions,norm_weight,eps)
    z=explicit_head(h[None,:],head_weight,bias,chunk)[0]
    J=explicit_head(j,head_weight,None,chunk).T.contiguous()
    g=conditional_gram(z.numpy(),J.numpy())
    return z,J,g

def tail_logits(base,norm_weight,eps,head_weight,bias=None,chunk=2048):
    h,_=rms_and_jacobian(base,torch.zeros((1,base.numel()),dtype=torch.float64),norm_weight,eps)
    return explicit_head(h[None,:],head_weight,bias,chunk)[0]
