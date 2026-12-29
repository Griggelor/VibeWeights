"""Optional paid review of seed anchors in an EK session. No serving changes."""
from collections import Counter
from itertools import combinations

from .advice11fd import MatchedInquiry, PREFIX
from .inquiry11ek import Question

ARMS = ('local', 'all', 'target', 'follow')


class AnchorInquiry(MatchedInquiry):
    """Reuse EK reservation, charging, reply validation and router rebuilding."""

    def __init__(self, seed, offers, *, arm):
        if arm not in ARMS:
            raise ValueError('unknown anchor strategy')
        super().__init__(seed, offers, confirm=True)
        self.arm = arm
        self._opened = set()
        self._anchors = {w:(label,n) for w,label,n in self.initial.weights if n>=2}
        self._class_sizes = Counter(label for _,label in self.seed)
        self._contexts = {w:tuple(sorted(t for t,bag in self.bags.items() if w in bag))
                          for w in self._anchors if w in self.words}

    def suspicions(self):
        """Use visible context overlap and confirmed labels, never teacher tables."""
        active = {w:label for w,label,n in self.router.weights if n>=2}
        reasons = {}
        for word,texts in self._contexts.items():
            if word in self._word or word not in active:
                continue
            label,n = self._anchors[word]
            if self.arm=='all':
                reasons[word] = 'offered'
            elif any(active[w]!=label for t in texts for w in self.bags[t] if w in active):
                reasons[word] = 'conflict'
            elif n<self._class_sizes[label] and any(
                    self.bags[t] & self.bags[u] == {word} for t,u in combinations(texts,2)):
                reasons[word] = 'separate'
        return reasons

    def answer(self, q, reply):
        before = set(self.gaps()) if self.arm=='follow' else None
        super().answer(q,reply)
        if before is not None and q.kind=='word' and q.item in self._anchors:
            self._opened.update(set(self.gaps())-before)

    def _options(self, hints):
        if self.arm=='local' or len(self.log)<PREFIX:
            yield from super()._options(hints)
            return
        review = self.suspicions()
        if review:
            # One paid word at a time. At equal evidence prefer wider coverage.
            for word,reason in review.items():
                priority = {'conflict':3,'separate':2,'offered':1}[reason]
                yield Question('word',word), priority+len(self._contexts[word])/(1+len(self.bags))
            return
        options = list(super()._options(hints))
        if self.arm=='follow':
            # Ask about repeated words in newly open offers only while open.
            counts = Counter(w for t in self.gaps() if t in self._opened for w in self.bags[t])
            repeated = [(q,u) for q,u in options if q.kind=='word' and counts[q.item]>=2]
            if repeated:
                options = repeated
        yield from options
