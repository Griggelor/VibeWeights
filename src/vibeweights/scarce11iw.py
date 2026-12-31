"""IA training conditioned on actual displacement. Only visible outcomes enter."""
from dataclasses import dataclass

from . import displace11ia as ia
from .visibility11gu import Report


def displaced(samples):
    """IA feature 4 counts changed slots, in quarters of a classroom."""
    selected = []
    for row in samples:
        x, full, reserve = row
        if (type(x) is not tuple or len(x) != 12 or type(x[4]) is not int
                or x[4] not in range(0, 101, 25) or x[5] != 100*int(not x[4])
                or any(type(v) is not int or not 0 <= v <= 320 for v in (full, reserve))):
            raise ValueError('inconsistent FT displacement')
        if x[4]:
            selected.append(row)
        elif full != reserve:
            raise ValueError('unchanged FT order produced different outcomes')
    return tuple(selected)


def visible(reports):
    if type(reports) is not tuple or len(reports) != 4 or any(type(r) is not Report for r in reports):
        raise ValueError('expected four FT reports')
    return sum(sum(r.counts) for r in reports)


@dataclass(frozen=True, slots=True)
class Decision:
    x: tuple
    predicted: int
    frozen: int

    @property
    def branch(self):
        return int(self.predicted > 0)

    @property
    def changed(self):
        return bool(self.x[4] and self.branch != int(self.frozen > 0))


class Auction:
    """IB teaching/replay adapter. Commit before the first payment, even on a tie."""
    def __init__(self, t, samples):
        if (type(t) is not int or t not in range(6) or type(samples) is not tuple
                or len(samples) > t//2 or displaced(samples) != samples):
            raise ValueError('invalid calibration history')
        self.t, self.samples = t, samples
        self.decision = None

    def order(self, rates, opening, *, probe):
        if type(probe) is not bool:
            raise ValueError('invalid FT branch')
        full = ia.gy.order(rates, opening)
        if self.t % 2:
            return full, full
        x = ia.features(rates, opening)
        alt = ia.gy.order(rates, opening-1)
        if bool(x[4]) != (full != alt):
            raise ArithmeticError('changed-slot count disagrees with purchase')
        if not probe:
            if self.decision is not None:
                raise ValueError('FT order already committed')
            def score(rows):
                return ia.predict(x, ia.learn(rows)) if rows else 0
            self.decision = Decision(x, score(self.samples), score(self.samples[:1]))
        elif self.decision is None or self.decision.x != x:
            raise ValueError('unmatched FT probe')
        return (alt if probe else full), full
