"""Bounded degree-two local head features, no learned shared routing.

Symmetric tensor features preserve the norm of the degree-two component.
Concatenate linear and quadratic features with fixed 1/sqrt(2) scaling:
for unit input the lifted vector is also unit norm. Only each owner's
own head weights are fitted with the existing online utility SGD.
"""
import math
import torch
from .abi import ContractError

POLICY='quadratic-online-sgd-v1'

def feature_width(width):
    if type(width) is not int or not 1<=width<=64:
        raise ContractError('quadratic head width')
    return width+width*(width+1)//2

def features(x):
    if not isinstance(x,torch.Tensor) or x.ndim!=1 or x.dtype!=torch.float32:
        raise ContractError('quadratic head input')
    feature_width(x.numel())
    if not torch.isfinite(x).all() or not 0<float(x.norm())<=1.000001:
        raise ContractError('quadratic head unit input')
    i,j=torch.triu_indices(x.numel(),x.numel(),device=x.device)
    q=x[i]*x[j]*torch.where(i==j,1.,math.sqrt(2.))
    z=torch.cat((x,q))/math.sqrt(2.)
    if not torch.isfinite(z).all() or float(z.norm())>1.000002:
        raise ContractError('quadratic head feature norm')
    return z
