"""Trainable bounded native value transport, independent of addressing.

Accepts a local posterior from a separately qualified address mechanism.
An explicit one-hot posterior is used ONLY in diagnostic oracle probes.
No text lookup, token selection, or expert admission.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .native_association import NativeAssociation

class NativeValueBank(nn.Module):
    def __init__(self,dim,slots,*,max_fraction=.25):
        super().__init__()
        if (type(dim) is not int or not 1<=dim<=4096 or type(slots) is not int or not 2<=slots<=64
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
                or not 0<max_fraction<=1):
            raise ContractError('native value dimensions')
        self.dim,self.slots,self.max_fraction=dim,slots,float(max_fraction)
        self.values=nn.Parameter(torch.zeros(slots,dim))

    def forward(self,posterior,target,*,first_position):
        return NativeAssociation.residual(self,posterior,target,first_position=first_position)
