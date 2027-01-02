"""Evaluator-only challenge stream. Never pass case objects or exam inputs to learners."""

from dataclasses import dataclass
from random import Random

LIMITS = (32, 128, 512, 1024, 2048, 4096)


@dataclass(frozen=True, slots=True, repr=False)
class _Rule:
    kind: str
    axis: int
    start: int
    k: int
    scaled: bool
    end: int
    variant: int

    def delta(self, x):
        n, m = x[self.axis], x[1 - self.axis]
        t = self.start
        if self.kind == "plain":
            return 0
        if self.kind == "bulk":
            return self.k * (n // t) * m
        if self.kind in ("step", "band"):
            if n < t or (self.kind == "band" and n > self.end):
                return 0
            return self.k * (m if self.scaled else 1)
        match self.variant:
            case 0:
                return 3 * ((n // t) % 2)
            case 1:
                return -2 * int(min(x) >= t)
            case 2:
                return m * int(n >= t and m % 2 == 0)
            case 3:
                return int(n >= t) - 3 * int(n > self.end)
            case 4:
                return 4 * int(max(x) >= t)
            case 5:
                return max(0, n - t + 1)
        raise ValueError("unknown variant")


@dataclass(frozen=True, slots=True, repr=False)
class _Case:
    _rule: _Rule
    _live: tuple
    _exam: tuple

    @property
    def kind(self):
        return self._rule.kind

    def value(self, x):
        if (type(x) is not tuple or len(x) != 2 or
                any(type(n) is not int or n < 1 for n in x)):
            raise ValueError("expected two positive integers")
        return x[0] * x[1] + self._rule.delta(x)

    def live(self, stage):
        if type(stage) is not int or not 0 <= stage < len(LIMITS):
            raise ValueError("invalid stage")
        return list(self._live[stage])

    def exam(self):
        return list(self._exam)


def _live(seed):
    rng = Random(f"live/{seed}")
    stages = []
    lower = 6
    for limit in LIMITS:
        # Sample the newly opened shell, with equal opportunity for either axis.
        batch = {}
        while len(batch) < 20:
            x = rng.randint(lower, limit), rng.randint(6, limit)
            batch[x if rng.randrange(2) else x[::-1]] = None
        stages.append(tuple(batch))
        lower = limit + 1
    return tuple(stages)


def _exam(rule, live, rng):
    forbidden = {x for stage in live for x in stage}
    items = {}

    def add(n, m):
        x = (n, m) if rule.axis == 0 else (m, n)
        if x not in forbidden:
            items[x] = None

    while len(items) < 16:
        add(rng.randint(6, 32), rng.randint(6, 32))
    t = rule.start
    edges = [t]
    if rule.kind == "band" or (rule.kind == "other" and rule.variant == 3):
        edges.append(rule.end + 1)
    if rule.kind == "bulk" or (rule.kind == "other" and rule.variant == 0):
        edges.extend(j * t for j in (2, 3) if j * t <= 4096)
    for edge in edges:
        for n in range(edge - 1, min(edge + 1, 4096) + 1):
            for m in (7, 22, 3851, 4096):
                add(n, m)
    while len(items) < 72:
        add(rng.randint(t, rule.end if rule.kind == "band" else 4096),
            rng.randint(t, 4096))
    while len(items) < 88:
        add(rng.randint(3500, 4096), rng.randint(3500, 4096))
    while len(items) < 100:
        add(rng.randint(6, 4096), rng.randint(6, 4096))
    result = list(items)
    rng.shuffle(result)
    return tuple(result)


def cases(seed):
    if type(seed) is not int:
        raise ValueError("expected integer seed")
    live = _live(seed)
    rng = Random(f"rules/{seed}")
    panel = []
    strata = ((33, 75), (76, 128), (129, 512), (513, 1024),
              (1025, 2048), (2049, 3300))
    for kind in ("plain", "step", "bulk", "band", "other"):
        axes = [0, 1] * 3
        widths = [2, 12, 47, 98, 310, 700]
        factors = [True, False] * 3
        ks = [-1, -2] * 3 if kind == "bulk" else rng.sample(
            [-4, -3, -2, -1, 1, 2, 3, 4, 5], 6)
        for values in (axes, widths, factors, ks):
            rng.shuffle(values)
        for i, bounds in enumerate(strata):
            t = rng.randint(*bounds)
            rule = _Rule(kind, axes[i], t, ks[i], factors[i], t + widths[i] - 1, i)
            exam = _exam(rule, live, Random(f"exam/{seed}/{kind}/{i}"))
            panel.append(_Case(rule, live, exam))
    rng.shuffle(panel)
    return panel
