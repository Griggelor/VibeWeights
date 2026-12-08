"""Bounded objectives for direct native competence and retention training."""
import math
import torch
from torch.nn import functional as F
from .abi import ContractError

def content_preference(correct_logp,incorrect_logp,*,margin=.5):
    """Mean token log-probability margin; lengths need not coincide."""
    if (not all(isinstance(t,torch.Tensor) and t.dtype==torch.float32 and t.ndim==1
                and 1<=t.numel()<=32 and torch.isfinite(t).all() for t in (correct_logp,incorrect_logp))
        or correct_logp.device!=incorrect_logp.device or type(margin) not in (int,float)
        or not math.isfinite(margin) or not 0<=margin<=4):
        raise ContractError('preference objective contract')
    return F.softplus(margin-correct_logp.mean()+incorrect_logp.mean())

def retention_kl(reference,actual):
    """Preserve native response distribution on authorized neutral practice."""
    if (not all(isinstance(t,torch.Tensor) and t.dtype==torch.float32 and t.ndim==2
                and 1<=t.shape[0]<=32 and 2<=t.shape[1]<=300000
                and torch.isfinite(t).all() for t in (reference,actual))
        or reference.shape!=actual.shape or reference.device!=actual.device):
        raise ContractError('retention objective contract')
    p=F.log_softmax(reference.detach(),dim=-1)
    q=F.log_softmax(actual,dim=-1)
    return (p.exp()*(p-q)).sum(-1).mean()
