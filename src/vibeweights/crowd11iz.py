"""One vote per exact row or documented family, with reversible IS evidence."""
from dataclasses import dataclass
from math import sumprod

from . import source11is as source
from .specialists11gh import name, normalized, vector


@dataclass(frozen=True, slots=True)
class Delivery:
    key: str
    row: tuple
    origin: str | None = None

    def __post_init__(self):
        name(self.key)
        if self.origin is not None:
            name(self.origin)
        if not any(vector(self.row)):
            raise ValueError('empty source')


def pool(deliveries, *, families=True):
    """Deduplicate before averaging. A missing origin is not a shared origin."""
    if type(deliveries) is not tuple or type(families) is not bool:
        raise ValueError('invalid delivery list')
    seen, roots = set(), {}
    width = None
    for d in deliveries:
        if type(d) is not Delivery or d.key in seen:
            raise ValueError('duplicate or invalid source')
        seen.add(d.key)
        width = len(vector(d.row, width))
        previous = roots.get(d.row)
        if previous is not None and d.origin is not None and previous != d.origin:
            raise ValueError('contradictory origin')
        roots[d.row] = previous or d.origin
    groups = {}
    for row, origin in roots.items():
        key = origin if families and origin is not None else row
        groups.setdefault(key, []).append(row)
    result = []
    for group in groups.values():
        # A sum and a mean have the same direction. Keep singleton rows exactly.
        row = group[0] if len(group) == 1 else tuple(map(sum, zip(*map(normalized, group), strict=True)))
        if any(row):
            result.append((row, len(group)))
    return tuple(sorted(result))


def compile_row(evidence, model, deliveries, families=True, guard=True):
    """Replay observed binary outcomes, without issuing any new paid questions."""
    if type(evidence) is not source.Evidence or type(model) is not source.Model or type(guard) is not bool:
        raise ValueError('invalid evidence or calibration')
    if type(deliveries) is not tuple or any(type(d) is not Delivery for d in deliveries):
        raise ValueError('missing deliveries')
    if tuple(sorted((d.key, d.row) for d in deliveries)) != evidence.sources:
        raise ValueError('origin list does not match the observed sources')
    groups = pool(deliveries, families=families)
    events = evidence.initial+tuple((x, y) for x, y in evidence.events if y is not None)
    accepted = tuple((q, n) for q, n in groups if not guard or n == 1 or
                     sum(1 if (sumprod(q, x) < 0) == (y < 0) else -1 for x, y in events) > 0)
    if len(accepted) == len(deliveries) and all(n == 1 for _, n in accepted):
        final = evidence
    else:
        agent = source.Receiver(evidence.word, evidence.initial,
                                tuple((str(i), q) for i, (q, _) in enumerate(accepted)))
        for x, y in evidence.events:
            t = agent.issue(x)
            agent.settle(t, None if y is None else t.chosen.answer == int(y < 0))
        final = agent.evidence()
    return final.compile(model), len(groups), len(groups)-len(accepted)
