"""Award temporary roles from paid success bits across evolving lineages."""
from dataclasses import dataclass
from itertools import permutations

from .specialists11gh import Expert, name, vector


def advance(previous, lessons, period):
    """Integer recurrence equal, up to scale, to new evidence plus a quarter of old."""
    if type(previous) is not Expert:
        raise ValueError('missing previous lineage')
    step = Expert.train(previous.source, previous.origin, lessons)
    if tuple(w for w, _ in previous.weights) != tuple(w for w, _ in step.weights):
        raise ValueError('incompatible training scope')
    # This representation retains exact quarter coefficients over generations.
    if type(period) is not int or period < 0:
        raise ValueError('invalid generation')
    delta = dict(step.weights)
    return Expert.build(previous.source, previous.origin,
                        {w: tuple(a+(4**period)*b for a, b in zip(row, delta[w], strict=True))
                         for w, row in previous.weights})


@dataclass(frozen=True, slots=True)
class Roles:
    """Rows are activities, columns are sources, scores share a fixed scale."""
    words: tuple
    sources: tuple
    scores: tuple
    period: int = 0

    @classmethod
    def begin(cls, words, sources):
        return cls(words, sources, ((0,)*len(sources),)*len(words))

    def __post_init__(self):
        if type(self.period) is not int or self.period < 0:
            raise ValueError('invalid period')
        for labels in (self.words, self.sources):
            if (type(labels) is not tuple or not labels
                    or len(set(map(name, labels))) != len(labels)):
                raise ValueError('ambiguous roles')
        if (type(self.scores) is not tuple or len(self.scores) != len(self.words)
                or len(self.words) != len(self.sources)):
            raise ValueError('incompatible dimensions')
        for row in self.scores:
            if any(not 0 <= v <= (len(self.sources)+1)*self.period*(2**self.period) for v in vector(row, len(self.sources))):
                raise ValueError('unreachable tally')

    def allocation(self, independent=False):
        if type(independent) is not bool:
            raise ValueError('invalid allocation')
        if independent:
            return tuple(row.index(max(row)) for row in self.scores)
        def utility(plan):
            return sum(row[j] for row, j in zip(self.scores, plan, strict=True))
        return max(permutations(range(len(self.sources))), key=utility)

    def trials(self, concentrated=False):
        if type(concentrated) is not bool:
            raise ValueError('invalid exploration')
        n = len(self.sources)
        if not concentrated or not self.period:
            return ((2,)*n,)*n
        return tuple(tuple(n+1 if j == winner else 1 for j in range(n)) for winner in self.allocation())

    def update(self, feedback, memory='decay', concentrated=False):
        if type(memory) is not str or memory not in ('decay', 'current', 'sum'):
            raise ValueError('unknown memory')
        schedule = self.trials(concentrated)
        if type(feedback) is not tuple or len(feedback) != len(schedule):
            raise ValueError('missing observations')
        output = []
        for prior, row, needs in zip(self.scores, feedback, schedule, strict=True):
            if type(row) is not tuple or len(row) != len(needs):
                raise ValueError('missing line')
            scores = []
            for old, paid, n in zip(prior, row, needs, strict=True):
                if (type(paid) is not tuple or len(paid) != n or any(type(v) is not bool for v in paid)):
                    raise ValueError('unpaid or malformed feedback')
                previous = {'decay': old, 'current': 0, 'sum': 2*old}[memory]
                # Express each success rate in equivalent wins per two trials.
                scaled = 2*(len(self.sources)+1)*sum(paid)//n
                scores.append(previous + scaled*(2**self.period))
            output.append(tuple(scores))
        return Roles(self.words, self.sources, tuple(output), self.period+1)
