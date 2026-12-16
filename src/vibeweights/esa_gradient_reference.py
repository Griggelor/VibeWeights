"""Independent vocabulary-head VJP reference; research-only, no fit authorization."""
import math
import torch

def head_vjp(gradient,weight,chunk=2048):
    """FP64 accumulation of actual upstream logit gradient against frozen weights.

    Return native head-input dtype. Never cast the full vocabulary matrix.
    """
    if (gradient.ndim!=2 or weight.ndim!=2 or gradient.shape[1]!=weight.shape[0]
        or min(gradient.shape)<1 or min(weight.shape)<1 or gradient.dtype!=weight.dtype
        or gradient.dtype not in (torch.float32,torch.bfloat16)
        or gradient.device.type!="cpu" or weight.device.type!="cpu" or weight.requires_grad
        or type(chunk) is not int or not 1<=chunk<=4096):
        raise ValueError("bounded frozen native head VJP contract")
    if not bool(torch.isfinite(gradient).all()):
        raise ValueError("nonfinite upstream gradient")
    result=torch.zeros((gradient.shape[0],weight.shape[1]),dtype=torch.float64)
    with torch.no_grad():
        for i in range(0,weight.shape[0],chunk):
            w=weight[i:i+chunk].double()
            if not bool(torch.isfinite(w).all()):raise ValueError("nonfinite frozen head tile")
            result.add_(gradient[:,i:i+chunk].double()@w)
    result=result.to(gradient.dtype)
    if not bool(torch.isfinite(result).all()):raise ValueError("nonfinite native input gradient")
    return result

def gradient_metrics(reference,actual):
    if reference.shape!=actual.shape or reference.ndim!=2 or reference.numel()==0:
        raise ValueError("matched actual gradient matrices")
    a,b=reference.detach().double(),actual.detach().double()
    if not bool(torch.isfinite(a).all() and torch.isfinite(b).all()):
        raise ValueError("finite actual gradients required")
    na,nb,nd=(float(v.norm()) for v in (a,b,a-b))
    return dict(reference_norm=na,actual_norm=nb,difference_norm=nd,
                relative_l2=nd/na if na else None,
                cosine=float((a*b).sum())/(na*nb) if na and nb else None,
                exact=bool(torch.equal(reference,actual)),max_abs_difference=float((a-b).abs().max()))

def within_limits(m,relative=.02,cosine=.999):
    r,c=m["relative_l2"],m["cosine"]
    return bool(r is not None and c is not None and math.isfinite(r) and math.isfinite(c)
                and r<=relative and c>=cosine)
