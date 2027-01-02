"""Find counterexamples to a remembered mask before generating more proposals.

A repaired mask remains a hypothesis. The ignored axes may still matter.
Only the caller provides observations. Neither predictions nor their symmetric
copies become evidence for the next update.
"""
from dataclasses import dataclass
from .dream_read import predict


@dataclass(frozen=True)
class Review:
    axes: tuple
    wrong: tuple
    conflicts: tuple
    proposal: int
    extrapolated: tuple


def review(mask,rows):
    predict(mask,'000000')
    # Read off which input coordinates can actually influence the old rule.
    axes = tuple(i for i in range(6) if any(
        ((mask>>j) ^ (mask>>(j^(32>>i)))) & 1 for j in range(64)))
    def key(x):
        return ''.join(x[i] for i in axes)
    facts = {}
    groups = {}
    for x,y in rows:
        predict(mask,x)
        if x in facts or type(y) is not int or y not in (0,1):
            raise ValueError('invalid observation')
        facts[x] = y
        groups.setdefault(key(x),set()).add(y)
    if not facts:
        raise ValueError('empty history')
    wrong = tuple(sorted(x for x,y in facts.items() if predict(mask,x)!=y))
    conflicts = tuple(sorted(k for k,values in groups.items() if len(values)>1))
    # A conflict falsifies the independence assumption itself. Abstain globally.
    if conflicts:
        return Review(axes,wrong,conflicts,mask,())
    proposal = mask
    extra = []
    for j in range(64):
        x = f'{j:06b}'
        labels = groups.get(key(x))
        if labels and predict(mask,x) not in labels:
            proposal ^= 1<<j
            if x not in facts:
                extra.append(x)
    return Review(axes,wrong,(),proposal,tuple(extra))
