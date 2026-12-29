"""Value a check under the actual FA verdict contract. Optional grouped jackknife."""
from dataclasses import dataclass
from math import fsum, sqrt

from .assess11fa import ACTIONS, Head, plan


def uncertainty(values):
    """Standard error across leave-one-group-out estimates."""
    n = len(values)
    if n < 2:
        raise ValueError('need two different calibration groups')
    average = fsum(values) / n
    return sqrt((n-1)/n * fsum((x-average)**2 for x in values))


@dataclass(frozen=True, slots=True)
class Projected:
    head: Head
    omissions: tuple = ()

    def __post_init__(self):
        if (type(self.head) is not Head or type(self.omissions) is not tuple
                or len(self.omissions) == 1 or any(type(h) is not Head for h in self.omissions)):
            raise ValueError('expected grouped assessment heads')

    @classmethod
    def from_groups(cls, groups):
        if len(groups) < 2 or any(not group for group in groups):
            raise ValueError('insufficient calibration groups')
        def fit(omit):
            return Head.fit(row for i, group in enumerate(groups) if i != omit for row in group)
        return cls(fit(None), tuple(fit(i) for i in range(len(groups))))

    def estimate(self, case):
        scores = self.head.estimate(case)
        if self.omissions:
            samples = [h.estimate(case) for h in self.omissions]
            for a in ACTIONS:
                scores[a] -= uncertainty([x[a] for x in samples])
        if case.same_origin:
            # Both admissible replies (False or None) have the same effect
            # as holding. A positive verdict is invalid under the FA contract.
            scores['check'] = scores['hold']
        return scores


def conserve(head, cases, budget):
    """Skip confirmations without informational value, leave the rest of the plan alone."""
    actions = plan(head, cases, budget)
    return tuple('hold' if c.same_origin and a == 'check' else a
                 for c, a in zip(cases, actions, strict=True))
