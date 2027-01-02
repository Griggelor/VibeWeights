"""PT12N35 evaluator only. Never pass a case or its metadata to a learner."""
from dataclasses import dataclass
from random import Random

__all__ = ["cases"]
_Pair = tuple[int, int]


def _draw(rng, low, high):
    # Multiples of four belong to the separate question channel.
    while True:
        n = rng.randint(low, high)
        if n % 4:
            return n


def _usage(seed):
    rng = Random(f"usage/{seed}")
    seen = {}
    while len(seen) < 120:
        i = len(seen)
        # Smooth growth with independent records, old work and occasional bursts.
        cap = min(4095, 31 + max(0, i - 6) ** 2 // 2)
        mode = rng.randrange(10)
        limits = [cap, cap]
        if mode < 2:
            limits = [31, 31]
        elif mode < 6:
            limits[mode % 2] = rng.choice((31, min(211, cap)))
        lows = [6, 6]
        if i >= 115:
            lows = [3900, 3900]
            limits = [4095, 4095]
        elif i in (72, 78):
            side = (seed + int(i == 78)) % 2
            limits[side] = cap
            lows[side] = 1001
            limits[1 - side] = 31
        elif i in (84, 94):
            lows = [cap * 3 // 4, cap * 3 // 4]
            limits = [cap, cap]
        elif i == 114:
            limits = [31, 31]
        x = tuple(_draw(rng, lo, hi) for lo, hi in zip(lows, limits))
        seen[x] = None
    return tuple(seen)


@dataclass(frozen=True, slots=True)
class _Rule:
    kind: str
    axis: int
    u: int
    v: int
    k: int
    h: int
    variant: int

    def delta(self, x):
        n, m = x[self.axis], x[1 - self.axis]
        p, q = n >= self.u, m >= self.v
        if self.kind == "plain":
            return 0
        if self.kind == "axis":
            return self.k * p * (m if self.variant % 2 else 1)
        if self.kind == "bulk":
            return self.k * (n // self.u) * m
        if self.kind == "joint":
            return self.k * p * q
        if self.kind == "double":
            return self.k * p + self.h * q
        if self.variant == 0:
            return self.k * (p and q and n < self.u + 410 and m < self.v + 330)
        if self.variant == 1:
            return self.k * (p != q)
        if self.variant == 2:
            return self.k * p * q * (1 + n - self.u)
        if self.variant == 3:
            return self.k * p + self.h * (m // self.v) * n
        return self.k * (p or q)


def _exam(rng, rule, usage):
    used = set(usage)
    result = []

    def add(n, m):
        x = (m, n) if rule.axis else (n, m)
        if x not in used:
            used.add(x)
            result.append(x)

    def near(t):
        return [i for i in range(t - 2, t + 3) if i % 4 and i < 4096]

    # Sample both sides even when the exact transition is reserved for probes.
    u, v = rule.u, rule.v
    edges = [(u, v)]
    if rule.kind == "other" and rule.variant == 0:
        edges.extend([(u + 410, v + 150), (u + 200, v + 330)])
    if rule.kind == "bulk" and 2 * u <= 4095:
        edges.append((2 * u, v))
    for a, b in edges:
        for n in near(a):
            for m in near(b):
                add(n, m)
    for n in near(u):
        for m in (9, 4001):
            add(n, m)
    for m in near(v):
        for n in (11, 4003):
            add(n, m)
    for low, high, count in ((6, 31, 8), (2900, 4095, 10)):
        target = len(result) + count
        while len(result) < target:
            add(_draw(rng, low, high), _draw(rng, low, high))
    while len(result) < 100:
        add(_draw(rng, 6, 4095), _draw(rng, 6, 4095))
    rng.shuffle(result)
    return tuple(result)


@dataclass(frozen=True, slots=True, repr=False)
class _Case:
    _rule: _Rule
    _usage: tuple[_Pair, ...]
    _test: tuple[_Pair, ...]

    @property
    def kind(self) -> str:
        return self._rule.kind

    def live(self) -> list[_Pair]:
        return list(self._usage)

    def exam(self) -> list[_Pair]:
        return list(self._test)

    def value(self, x: _Pair) -> int:
        return x[0] * x[1] + self._rule.delta(x)


def cases(seed: int) -> list[_Case]:
    usage = _usage(seed)
    rng = Random(f"panel/{seed}")
    strata = ((40, 100), (101, 320), (321, 840), (841, 1600), (1601, 2450))
    panel = []
    for kind in ("plain", "axis", "bulk", "joint", "double", "other"):
        first = [rng.randint(*bounds) for bounds in strata]
        second = [rng.randint(*bounds) for bounds in strata]
        axes = [0, 1, 0, 1, rng.randrange(2)]
        weights = [-4, -2, 1, 3, 5]
        for values in (first, second, axes, weights):
            rng.shuffle(values)
        for i, (axis, u, v, k) in enumerate(zip(axes, first, second, weights)):
            h = rng.choice([w for w in weights if abs(w) != abs(k)])
            rule = _Rule(kind, axis, u, v, k, h, i)
            exam = _exam(Random(f"exam/{seed}/{kind}/{i}"), rule, usage)
            panel.append(_Case(rule, usage, exam))
    rng.shuffle(panel)
    return panel
