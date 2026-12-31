"""PT11IB–IM. One paid IA contrast per local classroom, followed by two decisions."""
from dataclasses import dataclass, field, replace

from . import displace11ia as ia, grants11gy as gy
from .visibility11gu import Report


def arrival(order):
    if (type(order) is not tuple or any(type(i) is not int for i in order)
            or sorted(order) != [0, 1, 2, 3]):
        raise ValueError('incomplete or duplicate FT delivery')
    return order


def _total(reports):
    if type(reports) is not tuple or len(reports) != 4 or any(type(r) is not Report for r in reports):
        raise ValueError('missing or foreign paid feedback')
    return sum(sum(r.counts) for r in reports)


@dataclass(frozen=True, slots=True)
class Price:
    """The two calibration paths share only their initial offers and opening.

    Refit when the second pair of reports arrives. Withdrawal is prospective,
    irreversible in this course, and leaves historical payments untouched.
    """
    t: int = 0
    design: tuple = ()
    visible: tuple = (0, 0)
    model: tuple = field(init=False, default=())
    retired: bool = False

    def __post_init__(self):
        if (type(self.t) is not int or not 0 <= self.t <= 6 or type(self.retired) is not bool
                or self.retired and self.t < 4):
            raise ValueError('invalid FT price lifecycle')
        # Four students, eight applications per period, five visible parts each.
        if (type(self.visible) is not tuple or len(self.visible) != 2
                or any(type(n) is not int or not 0 <= n <= 160*min(2, self.t) for n in self.visible)):
            raise ValueError('invalid visible FT totals')
        x = self.design
        if (type(x) is not tuple or len(x) != (12 if self.t else 0)
                or any(type(v) is not int for v in x)
                or self.t and (x[0] != 100 or x[1] not in (0, 100) or x[5] not in (0, 100)
                               or any(v not in range(0, 101, 25) for v in x[2:5])
                               or x[2]+x[3] > 100 or min(x[6:]) < 0)):
            raise ValueError('invalid FT price features')
        # Coefficients are derived, never trusted as an independent input.
        if self.t >= 2 and not self.retired:
            object.__setattr__(self, 'model', ia.learn(((x, *self.visible),)))

    def withdraw(self):
        if self.t != 4 or self.retired or not self.model:
            raise ValueError('unexpected FT price withdrawal')
        return replace(self, retired=True)

    def order(self, rates, opening, *, probe=False):
        if (type(probe) is not bool or not 0 <= self.t < 6 or probe and self.t > 1
                or type(rates) is not tuple or len(rates) != 4
                or type(opening) is not int or not 0 <= opening <= 8):
            raise ValueError('invalid FT price request')
        flex = gy.order(rates, opening)
        if self.t < 2:
            choice = gy.order(rates, opening-1) if probe and not self.t else flex
        elif self.retired:
            choice = flex
        else:
            choice = ia.choose(rates, opening, self.t, self.model)
        return choice, flex

    def observe(self, rates, opening, reports, alternate=()):
        full = _total(reports)
        if self.t >= 2:
            if self.t >= 6 or alternate:
                raise ValueError('unexpected FT training sample')
            return replace(self, t=self.t+1)
        design = self.design if self.t else ia.features(rates, opening)
        sums = self.visible[0]+full, self.visible[1]+_total(alternate)
        return Price(self.t+1, design, sums)
