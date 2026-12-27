"""Select disjoint lexical questions before seeing answers. Keep revisions isolated."""
from dataclasses import dataclass, replace

from .alias11ef import Lexicon
from .mutual11ef2 import Links


@dataclass(frozen=True, slots=True)
class Review:
    offers: Links
    order: tuple
    replies: tuple = ()

    def __post_init__(self):
        if (type(self.offers) is not Links or type(self.order) is not tuple
                or len(self.order) != len(self.offers.pairs)
                or any(type(i) is not int for i in self.order)
                or sorted(self.order) != list(range(len(self.order)))
                or type(self.replies) is not tuple or len(self.replies) > len(self.order)
                or any(type(v) is not bool for v in self.replies)):
            raise ValueError('invalid review state')

    def next_pair(self):
        if len(self.replies) == len(self.order):
            return None
        i, j = self.offers.pairs[self.order[len(self.replies)]]
        return self.offers.cues[i], self.offers.terms[j]

    def answer(self, pair, approved):
        expected = self.next_pair()
        if (expected is None or type(pair) is not tuple or not all(type(w) is str for w in pair)
                or pair != expected or type(approved) is not bool):
            raise ValueError('unexpected question or answer')
        return replace(self, replies=self.replies+(approved,))

    def revise(self, index, approved):
        if (type(index) is not int or not 0 <= index < len(self.replies)
                or type(approved) is not bool):
            raise ValueError('invalid revision')
        return replace(self, replies=self.replies[:index]+(approved,)+self.replies[index+1:])

    def confirmed(self):
        pairs = tuple(sorted(self.offers.pairs[self.order[i]]
                             for i, ok in enumerate(self.replies) if ok))
        return replace(self.offers, pairs=pairs)


def propose(tables, budget):
    if (type(tables) is not tuple or not tables or any(type(t) is not Lexicon for t in tables)
            or type(budget) is not int):
        raise ValueError('expected dense readouts and integer budget')
    terms, cues = tables[0].terms, tables[0].cues
    if (not 0 <= budget <= min(len(terms), len(cues)) or min(len(terms), len(cues)) < 2
            or any(t.terms != terms or t.cues != cues for t in tables)):
        raise ValueError('incompatible vocabulary or budget')
    # For equal maxima the runner-up has the very same value, hence zero gap.
    evidence = {}
    for table in tables:
        rows = [list(table.row(c)) for c in cues]
        columns = list(zip(*rows, strict=True))
        left = [sorted(row, reverse=True)[:2] for row in rows]
        right = [sorted(col, reverse=True)[:2] for col in columns]
        for i, row in enumerate(rows):
            for j, score in enumerate(row):
                rival = max(best[1] if score == best[0] else best[0] for best in (left[i], right[j]))
                gap = score-rival
                counts = evidence.setdefault((i, j), [0, 0, 0])
                counts[0] += int(score >= 13 and gap >= 6)
                counts[1] += gap
                counts[2] += score
    chosen, used_x, used_y = [], set(), set()
    for i, j in sorted(evidence, key=evidence.get, reverse=True):
        if len(chosen) == budget:
            break
        if i not in used_x and j not in used_y:
            chosen.append((i, j))
            used_x.add(i)
            used_y.add(j)
    offers = Links(terms, cues, tuple(sorted(chosen)))
    return Review(offers, tuple(offers.pairs.index(p) for p in chosen))
