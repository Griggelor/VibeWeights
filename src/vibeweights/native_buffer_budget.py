"""Exact named logical buffer ceilings, not total allocator peak limits."""
from .abi import ContractError

def require_bytes(name,required,limit):
    if type(required) is not int or not 0<=required<2**63:
        raise ContractError(name+" byte accounting")
    if limit is None:return
    if type(limit) is not int or not 0<=limit<2**63:
        raise ContractError(name+" budget contract")
    if required>limit:raise ContractError(name+" budget exceeded")
