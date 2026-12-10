"""Staged replacement of a local domain gate, without altering known values.

A newly qualified gate may be paired with the existing unknown residual.
This helper only binds frozen material; it does not qualify or admit it.
"""
import copy
import torch
from .abi import ContractError
from .native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer

def bind_domain_candidate(parent,gate):
    if (type(parent) is not NativeUnknownRenderer or type(gate) is not NativeDomainGate
            or parent.training or gate.training or parent.dim!=gate.dim
            or any(p.requires_grad for p in parent.parameters())
            or any(p.requires_grad for p in gate.parameters())
            or gate.threshold.device!=parent.unknown_value.device
            or parent.unknown_value.dtype!=torch.float32
            or not torch.isfinite(parent.unknown_value).all()
            or any(p.dtype!=torch.float32 or not torch.isfinite(p).all() for p in gate.parameters())
            or not torch.isfinite(gate.threshold)):
        raise ContractError('frozen domain candidate binding')
    candidate=NativeUnknownRenderer(copy.deepcopy(gate),max_fraction=parent.max_fraction)
    with torch.no_grad():candidate.unknown_value.copy_(parent.unknown_value)
    return candidate.eval().requires_grad_(False)
