"""Append-only value-bank construction, not autonomous address learning.

Old rows are copied into a non-parameter buffer; only new rows can be
optimized. This is a staged research building block, not Catalog admission.
The caller owns model binding, calibration, qualification and persistence.
"""
import hashlib
import json
from types import SimpleNamespace
import torch
from torch import nn
from .abi import ContractError
from .native_association import NativeAssociation
from .native_value_bank import NativeValueBank


def _digest(values,cap):
    if (not isinstance(values,torch.Tensor) or values.ndim!=2
            or values.dtype!=torch.float32 or not torch.isfinite(values).all()
            or not 2<=values.shape[0]<=64 or not 1<=values.shape[1]<=4096):
        raise ContractError('value material tensor')
    v=values.detach().cpu().contiguous()
    h=hashlib.sha256()
    h.update(json.dumps({'contract':'native-value-bank-state-v1','shape':list(v.shape),
        'dtype':'float32','max_fraction':cap},sort_keys=True,separators=(',',':'),allow_nan=False).encode())
    h.update(v.view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def value_bank_digest(bank):
    if type(bank) is not NativeValueBank or bank.values.shape!=(bank.slots,bank.dim):
        raise ContractError('value material bank')
    return _digest(bank.values,bank.max_fraction)


def lift_posterior(posterior,additional):
    """Preserve old slot probabilities; move unknown to the new last slot."""
    if (not isinstance(posterior,torch.Tensor) or posterior.dtype!=torch.float32
            or posterior.ndim!=2 or not 1<=posterior.shape[0]<=32
            or not 3<=posterior.shape[1]<=65 or type(additional) is not int
            or not 1<=additional<=64 or posterior.shape[1]-1+additional>64
            or not torch.isfinite(posterior).all() or (posterior<0).any()
            or not torch.allclose(posterior.sum(-1),torch.ones_like(posterior[:,0]),atol=1e-5)):
        raise ContractError('value extension posterior')
    return torch.cat((posterior[:,:-1],posterior.new_zeros((posterior.shape[0],additional)),
                      posterior[:,-1:]),dim=-1)


class NativeValueExtension(nn.Module):
    """One bounded append operation over a pinned frozen parent value bank.

    No parent parameters exist in this module. Old-only invocations retain
    the exact original contraction shape and residual arithmetic. A changed
    address posterior or mixed old/new invocation is not promised identical.
    """
    def __init__(self,parent,*,additional,expected_parent_sha256):
        super().__init__()
        if (type(parent) is not NativeValueBank or parent.training
                or any(p.requires_grad for p in parent.parameters())
                or type(additional) is not int or not 1<=additional<=64-parent.slots
                or type(expected_parent_sha256) is not str
                or value_bank_digest(parent)!=expected_parent_sha256):
            raise ContractError('frozen pinned value parent required')
        self.dim=parent.dim;self.old_slots=parent.slots
        self.slots=parent.slots+additional;self.max_fraction=parent.max_fraction
        self.parent_sha256=expected_parent_sha256
        self.register_buffer('parent_values',parent.values.detach().clone())
        self.new_values=nn.Parameter(parent.values.new_zeros((additional,self.dim)))

    @property
    def values(self):
        return torch.cat((self.parent_values,self.new_values),dim=0)

    def verify_parent(self):
        if _digest(self.parent_values,self.max_fraction)!=self.parent_sha256:
            raise ContractError('value extension parent changed')
        return True

    def forward(self,posterior,target,*,first_position):
        # On an old-only call keep the exact pre-extension contraction.
        # The reused residual method validates all remaining input fields.
        if (isinstance(posterior,torch.Tensor) and posterior.ndim==2
                and posterior.shape[1]==self.slots+1
                and not torch.count_nonzero(posterior[:,self.old_slots:self.slots])):
            prior=torch.cat((posterior[:,:self.old_slots],posterior[:,-1:]),dim=-1)
            binding=SimpleNamespace(dim=self.dim,slots=self.old_slots,
                max_fraction=self.max_fraction,values=self.parent_values)
            return NativeAssociation.residual(binding,prior,target,first_position=first_position)
        return NativeAssociation.residual(self,posterior,target,first_position=first_position)

    @torch.no_grad()
    def materialize(self):
        """Return a frozen ordinary bank; no promotion or address change.

        New full-width contractions may round differently; callers must
        separately qualify native generation and retention after export.
        """
        self.verify_parent()
        if (self.new_values.shape!=(self.slots-self.old_slots,self.dim)
                or self.new_values.dtype!=torch.float32
                or not torch.isfinite(self.new_values).all()):
            raise ContractError('value extension candidate material')
        result=NativeValueBank(self.dim,self.slots,max_fraction=self.max_fraction).to(self.parent_values.device)
        result.values.copy_(self.values)
        if not torch.equal(result.values[:self.old_slots],self.parent_values):
            raise ContractError('value extension copy')
        return result.eval().requires_grad_(False)
