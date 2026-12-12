"""Frozen local relevance + complete-span identity + native value transport.

Experimental single-entity binding only. No host entity or slot input.
The domain gate is evaluated before localization; collision never emits
a known value or an unknown value. No new weights or active admission.
"""
import torch
from .abi import ContractError
from .local_association_extension import LocalAssociationExtension
from .native_unknown_renderer import NativeUnknownRenderer, NativeDomainGate
from .native_intent_attention import NativeIntentAttention
from .native_entity_span import NativeEntitySpanLocator, whole_span_scores, span_posterior


@torch.no_grad()
def compose_located_memory(extension, unknown, locator, source, target, *, prompt_len, intent_gate=None):
    # The optional frozen candidate is a local learned module, not a host decision.
    if type(unknown) is not NativeUnknownRenderer:
        raise ContractError('located memory unknown binding')
    gate = unknown.gate if intent_gate is None else intent_gate
    if (type(gate) not in (NativeDomainGate, NativeIntentAttention) or gate.training
            or any(p.requires_grad for p in gate.parameters()) or gate.dim != unknown.dim
            or gate.threshold.device != unknown.gate.threshold.device
            or not torch.isfinite(gate.threshold)):
        raise ContractError('located intent binding')
    if (type(extension) is not LocalAssociationExtension
            or type(unknown) is not NativeUnknownRenderer
            or type(locator) is not NativeEntitySpanLocator
            or any(m.training or any(p.requires_grad for p in m.parameters())
                   for m in (extension, unknown, locator))
            or extension.dim != unknown.dim or extension.dim != locator.dim
            or extension.max_fraction != unknown.max_fraction
            or locator.max_span > min(extension.parent.max_span, extension.addition.max_span)
            or not isinstance(source, torch.Tensor) or not isinstance(target, torch.Tensor)
            or source.ndim != 3 or target.ndim != 3
            or source.shape[0] != 1 or target.shape[0] != 1
            or source.shape[-1] != extension.dim or target.shape[-1] != extension.dim
            or source.dtype != torch.float32 or target.dtype != torch.float32
            or source.device != target.device or source.device != extension.parent.keys.device
            or source.device != locator.network[0].weight.device
            or source.device != unknown.gate.threshold.device
            or type(prompt_len) is not int or not 1 <= prompt_len <= target.shape[1] <= 256
            or source.shape[1] != prompt_len
            or not torch.isfinite(source).all() or not torch.isfinite(target).all()):
        raise ContractError('located memory binding')
    relevant = gate(target[:, :prompt_len]) >= gate.threshold
    if not bool(relevant[0]):
        return (torch.zeros_like(target), torch.zeros(1, dtype=torch.long, device=target.device),
                torch.full((1,), extension.slots, dtype=torch.long, device=target.device),
                relevant, None)
    scores, bounds = locator(source)
    span = bounds[int(scores[0].argmax())]
    post = []
    for bank in (extension.parent, extension.addition):
        s = whole_span_scores(bank, source, span)
        # dev327 selected exactly zero threshold/margin offsets.
        post.append(span_posterior(s, float(bank.threshold), float(bank.margin))[None, :])
    old, new = post
    oi, ni = old.argmax(-1), new.argmax(-1)
    route = (oi != extension.parent.slots).long() + 2 * (ni != extension.addition.slots).long()
    slot = torch.where(route == 1, oi, torch.where(route == 2, ni + extension.parent.slots,
                       torch.full_like(oi, extension.slots)))
    if int(route[0]) == 1:
        delta = extension.parent.residual(old, target, first_position=prompt_len - 1)
    elif int(route[0]) == 2:
        delta = extension.addition.residual(new, target, first_position=prompt_len - 1)
    elif int(route[0]) == 0:
        value = unknown.unknown_value.double().reshape(1, 1, -1)
        cap = target.double().norm(dim=-1, keepdim=True) * extension.max_fraction
        scale = torch.minimum(torch.ones_like(cap), cap / value.norm(dim=-1, keepdim=True).clamp_min(1e-12))
        mask = torch.arange(target.shape[1], device=target.device) >= prompt_len - 1
        delta = (value * scale).float() * mask[None, :, None]
    else:
        delta = torch.zeros_like(target)
    if not torch.isfinite(delta).all():
        raise ContractError('located memory nonfinite')
    return delta, route, slot, relevant, span
