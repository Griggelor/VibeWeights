"""Bounded additive correction of a frozen associative material.

The original keys, thresholds and values are retained as a frozen child.
Only an additive value correction is trainable; no slot or token label
is supplied by the host at inference. The aggregate residual keeps the
original cap. This is a staged candidate, not an in-place revision.
"""
from types import SimpleNamespace
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .native_association import NativeAssociation
from .native_span_association import NativeSpanAssociation


class NativeValueCorrection(nn.Module):
    def __init__(self,parent):
        super().__init__()
        if (type(parent) is not NativeSpanAssociation or parent.training
                or any(p.requires_grad or p.dtype!=torch.float32 for p in parent.parameters())
                or not torch.isfinite(parent.values).all()):
            raise ContractError('frozen span association parent')
        self.parent=parent
        self.dim=parent.dim;self.slots=parent.slots;self.max_fraction=parent.max_fraction
        self.correction=nn.Parameter(torch.zeros_like(parent.values))

    def scores(self,prefix):
        with torch.no_grad():return self.parent.scores(prefix)

    def residual(self,posterior,target,*,first_position):
        if self.parent.training or any(p.requires_grad for p in self.parent.parameters()):
            raise ContractError('correction parent changed training state')
        binding=SimpleNamespace(dim=self.dim,slots=self.slots,max_fraction=self.max_fraction,
            values=self.parent.values.detach()+self.correction)
        return NativeAssociation.residual(binding,posterior,target,first_position=first_position)


def first_token_competition(logits,correct,alternatives,*,margin=1.):
    """Auxiliary margin against explicit competing first tokens.

    Whole-answer CE still trains all answer tokens and EOS. No restricted
    vocabulary or logit modification is performed at inference.
    """
    if (not isinstance(logits,torch.Tensor) or logits.ndim!=1 or logits.dtype!=torch.float32
            or not torch.isfinite(logits).all() or type(correct) is not int
            or not 0<=correct<logits.numel() or type(alternatives) is not tuple
            or not 1<=len(alternatives)<=8 or len(set(alternatives))!=len(alternatives)
            or any(type(t) is not int or not 0<=t<logits.numel() or t==correct for t in alternatives)
            or type(margin) not in (int,float) or not 0<=margin<=4):
        raise ContractError('first token competition')
    return F.softplus(logits[list(alternatives)]-logits[correct]+margin).mean()
