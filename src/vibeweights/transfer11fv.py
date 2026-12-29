"""Frozen experimental review schedule with optional prototype advice."""
from math import hypot, fsum, isfinite

from .advice11fd import MatchedInquiry, PREFIX
from .inquiry11ek import Question


def similarity(a, b):
    denom = hypot(*a)*hypot(*b)
    if not denom or not isfinite(denom):
        raise ValueError('invalid vector norm')
    return fsum(x*y for x,y in zip(a,b,strict=True))/denom


class Review(MatchedInquiry):
    def __init__(self, seed, offers):
        super().__init__(seed, offers, confirm=True)
        self._anchors = {w:(label,n) for w,label,n in self.initial.weights if n>=2}
        self.prototypes = {label:min((w for w,(y,n) in self._anchors.items() if y==label),
                                     key=lambda w:(-self._anchors[w][1],w))
                           for label in self.initial.labels}
        self.candidates = tuple(sorted(w for w,(label,n) in self._anchors.items()
                                       if n < sum(y==label for _,y in self.seed)
                                       and sum(w in bag for bag in self.bags.values()) >= 2))
        self.schedule = None

    def freeze(self, vectors, keys, *, screen, bonus):
        if self.schedule is not None or len(self.log)!=PREFIX or self._pending is not None:
            raise ValueError('expected unplanned paid prefix')
        order = self.candidates
        if screen:
            def agreement(w):
                y = self._anchors[w][0]
                return similarity(vectors[w], vectors[self.prototypes[y]])
            order = tuple(w for w in sorted(order,key=lambda w:(agreement(w),w)) if agreement(w)<.75)
        hints = {}
        if bonus:
            for w in sorted(keys):
                first, second, *_ = sorted((similarity(vectors[w],vectors[p])
                                            for p in self.prototypes.values()),reverse=True)
                hints[w] = 100 if first>=.8 and first-second>=.4 else 0
        self.schedule = order
        return hints

    def _options(self, hints):
        if len(self.log) >= PREFIX:
            if self.schedule is None:
                raise ValueError('missing review plan')
            for w in self.schedule:
                if w not in self._word:
                    yield Question('word',w), 1.
                    return
        yield from super()._options(hints)
