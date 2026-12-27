"""Two-phase role learning. Simulated readings are scored but never retained."""
from dataclasses import dataclass
from fractions import Fraction

from .roles11dg import RoleReader


@dataclass(frozen=True)
class Offer:
    text: str
    names: tuple

    def __post_init__(self):
        if (type(self.text) is not str or not 1 <= len(self.text) <= 512
                or type(self.names) is not tuple or len(self.names) != 2
                or any(type(n) is not str or not n.isascii() or not n.isalpha()
                       or not n.istitle() for n in self.names)
                or len(set(self.names)) != 2
                or any(self.text.split().count(n) != 1 for n in self.names)
                or any(not w.isascii() or not w.isalpha() for w in self.text.split(' '))):
            raise ValueError('bad role request')

    def variants(self, model):
        first, second = sorted(self.names)
        words = self.text.split()
        for word in sorted(set(words)):
            if (word.islower() and word[-1] in model.endings
                    and word not in model.background and words.count(word) == 1):
                yield (self.text, first, word, second)
                yield (self.text, second, word, first)


class Curriculum:
    """The host supplies the protected training history. A child never edits its parent."""
    def __init__(self, examples):
        self.examples = tuple(tuple(row) for row in examples)
        self.model = RoleReader.fit(self.examples)
        if any(self.model.discover(t, (a, b)) != (a, v, b) for t, a, v, b in self.examples):
            raise ValueError('old or new lesson no longer readable')

    def _values(self, pool):
        return tuple(self.model.discover(o.text, o.names) for o in pool)

    def revise(self, offer, reading, pool):
        if offer not in pool or type(reading) is not tuple or len(reading) != 3:
            raise ValueError('missing or malformed resolution')
        a, verb, b = reading
        if {a, b} != set(offer.names) or offer.text.split().count(verb) != 1:
            raise ValueError('resolution does not describe the offer')
        child = Curriculum(self.examples+((offer.text, a, verb, b),))
        for old, new in zip(self._values(pool), child._values(pool), strict=True):
            if old is not None and old != new:
                raise ValueError('changed previously readable offer')
        return child

    def ask(self, pool):
        if (type(pool) is not tuple or len(pool) > 64
                or len(set(o.text for o in pool)) != len(pool)):
            raise ValueError('invalid candidate pool')
        old = self._values(pool)
        options = []
        for offer, result in zip(pool, old, strict=True):
            if result is not None:
                continue
            gains = []
            for _, a, v, b in offer.variants(self.model):
                try:
                    candidate = self.revise(offer, (a, v, b), pool)
                except ValueError:
                    gains.append(0)
                else:
                    gains.append(sum(y is None and x is not None
                                     for x, y in zip(candidate._values(pool), old, strict=True)))
            if any(gains):
                options.append((Fraction(sum(gains), len(gains)), offer))
        if not options:
            return None
        return min(options, key=lambda x: (-x[0], x[1].text))[1]
