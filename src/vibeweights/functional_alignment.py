"""Local functional alignment objective for frozen native suffix training."""
import math
import torch
from torch.nn import functional as F
from .abi import ContractError

def functional_alignment(reference,actual,delta,desired,*,structural_weight=.25):
    """Only candidate-connected tensors receive gradients; references detached.

    KL(reference || actual) on the complete native vocabulary plus relative
    residual error. Neither an independent semantic oracle nor admission.
    """
    if (not all(isinstance(t,torch.Tensor) and t.dtype==torch.float32 and torch.isfinite(t).all()
                for t in (reference,actual,delta,desired))
        or reference.shape!=actual.shape or reference.ndim!=1 or not 2<=reference.numel()<=300000
        or delta.shape!=desired.shape or delta.ndim!=3 or delta.shape[0]!=1
        or not 1<=delta.shape[1]<=128 or not 1<=delta.shape[2]<=4096
        or reference.device!=actual.device or delta.device!=desired.device or delta.device!=actual.device
        or type(structural_weight) not in (int,float) or not math.isfinite(structural_weight)
        or not 0<=structural_weight<=1):
        raise ContractError('functional alignment contract')
    log_ref=F.log_softmax(reference.detach(),dim=-1)
    log_actual=F.log_softmax(actual,dim=-1)
    native=(log_ref.exp()*(log_ref-log_actual)).sum()
    ref_delta=desired.detach()
    structural=(delta-ref_delta).square().mean()/ref_delta.square().mean().clamp_min(1e-12)
    loss=native+structural_weight*structural
    if not torch.isfinite(loss):raise ContractError('functional alignment nonfinite')
    return loss,native,structural
