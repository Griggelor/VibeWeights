"""Small, scoped two-stage curricula on top of a three-subject learner.

Calibrations are known correspondences of sensor coordinates, without task
labels. Demonstrations teach operations on two binary decisions. The supplied
dependency graph and subject order are explicit scaffolds.
"""
from dataclasses import dataclass, replace
from itertools import permutations, product
from math import isfinite

from .school10 import require


def _vector(x):
    require(type(x) is tuple and len(x) == 3 and
            all(type(v) in (float, int) and isfinite(v) for v in x), "invalid sensor")
    return x


def _bit(value):
    require(type(value) is int and value in (0,1), "invalid decision")
    return value


def transform(x, axes):
    """Signed, one-based axis indices describe the encoder, e.g. (2,-3,1)."""
    _vector(x)
    require(type(axes) is tuple and all(type(i) is int for i in axes) and
            sorted(abs(i) for i in axes) == [1,2,3], "invalid transformation")
    return tuple(x[abs(i)-1] if i > 0 else -x[abs(i)-1] for i in axes)


@dataclass(frozen=True)
class Calibration:
    world: str
    alternatives: tuple

    def __post_init__(self):
        require(type(self.world) is str and self.world and type(self.alternatives) is tuple
                and self.alternatives, "invalid calibration")
        for mapping in self.alternatives:
            transform((0,0,0), mapping)

    @classmethod
    def infer(cls, world, anchors):
        require(type(world) is str and world, "missing world")
        mappings = [tuple(a*b for a,b in zip(order,signs))
                    for order in permutations((1,2,3)) for signs in product((-1,1),repeat=3)]
        for source, canonical, received in anchors:
            require(source == world, "mixed worlds")
            _vector(received)
            mappings = [axes for axes in mappings if transform(canonical, axes) == received]
            require(mappings, "inconsistent calibration")
        return cls(world, tuple(mappings))

    def decode(self, world, received):
        require(world == self.world, "wrong world")
        _vector(received)
        if len(self.alternatives) != 1:
            return None
        values = [None]*3
        for axis, reading in zip(self.alternatives[0], received, strict=True):
            values[abs(axis)-1] = reading if axis > 0 else -reading
        return tuple(values)


@dataclass(frozen=True)
class Stage:
    source: str
    labels: tuple

    def __post_init__(self):
        require(type(self.source) is str and self.source and type(self.labels) is tuple
                and len(self.labels) == 4, "invalid lesson")
        for label in self.labels:
            _bit(label)

    @classmethod
    def learn(cls, source, demonstrations):
        require(type(source) is str and source, "missing source")
        cells = [None]*4
        for a,b,y in demonstrations:
            i = 2*_bit(a)+_bit(b)
            require(cells[i] in (None,_bit(y)), "contradictory demonstration")
            cells[i] = y
        require(None not in cells, "incomplete demonstrations")
        return cls(source, tuple(cells))

    def apply(self, a, b):
        return self.labels[2*_bit(a)+_bit(b)]


@dataclass(frozen=True)
class Curriculum:
    subjects: tuple
    middle: Stage | None = None
    final: Stage | None = None

    def __post_init__(self):
        require(type(self.subjects) is tuple and len(self.subjects) == 3 and
                len(set(self.subjects)) == 3 and
                all(type(s) is str and s for s in self.subjects), "invalid prerequisites")
        require(self.final is None or self.middle is not None, "missing first stage")
        if self.final is not None:
            require(self.middle.source != self.final.source, "reused evidence")

    def teach(self, level, source, demonstrations):
        require(level in ("middle","final"), "unknown stage")
        stage = Stage.learn(source, demonstrations)
        if level == "middle":
            # A new upstream lesson invalidates its dependent certification.
            return replace(self, middle=stage, final=None)
        return replace(self, final=stage)

    def withdraw(self, source):
        if self.middle is not None and self.middle.source == source:
            return replace(self, middle=None, final=None)
        require(self.final is not None and self.final.source == source, "unknown source")
        return replace(self, final=None)

    def solve(self, readings, calibration, world, decide):
        """Return basic decisions, intermediate result and final prediction.

        Only the three subject names and decoded inputs reach the learner.
        Missing prerequisites cannot be replaced with a default negative label.
        """
        require(world == calibration.world, "wrong world")
        require(set(readings) <= set(self.subjects), "unexpected subject")
        bits = []
        for subject in self.subjects:
            x = calibration.decode(world, readings[subject]) if subject in readings else None
            value = None if x is None else decide(subject, x+(1.,))
            bits.append(None if value is None else _bit(value))
        a,b,c = bits
        middle = final = None
        if self.middle and a is not None and b is not None:
            middle = self.middle.apply(a,b)
        if self.final and middle is not None and c is not None:
            final = self.final.apply(middle,c)
        return tuple(bits), middle, final
