"""Compile paired teacher judgements into local, separately removable heads."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256

from .assurance11do import Guarded, Veto, features
from .neighbors11dk import Neighbors, _context
from .reader11dm import Reader


def _token(pair):
    return sha256(repr(pair).encode()).digest()


@dataclass(frozen=True)
class Heads:
    rejection: Veto
    solo: Veto
    lesson: Neighbors

    def install(self, reader):
        return Guarded(Reader(reader.roles, reader.local, lesson=self.lesson),
                       self.rejection, self.solo)


class Contrasts:
    """An offer has two unordered texts, exactly one of which warrants a reading."""

    def __init__(self, base, names, offers, anchors, prior=Veto()):
        if type(base) is not Reader or base.choice is not None or base.lesson is not None:
            raise ValueError('unassisted base required')
        roles = base.roles
        self.base, self.names = base, names
        keep, single = set(), set()
        for text, pair in anchors:
            keys = features(roles, text, pair)
            keep.update(keys)
            if roles.discover(text, pair) is not None:
                single.update(keys)
        if not single:
            raise ValueError('missing protected examples')
        if type(prior) is not Veto or prior.patterns & keep:
            raise ValueError('incompatible previous policy')
        self.prior = prior
        self.single = single
        self.rows = {}
        self.changes = {}
        for pair in offers:
            if type(pair) is not tuple or len(pair) != 2 or pair[0] == pair[1]:
                raise ValueError('expected contrast')
            a, b = key = tuple(sorted(pair))
            for t in key:
                if t in self.rows or _context(roles, t, names) is None:
                    raise ValueError('ambiguous offer or missing competitor')
                self.rows[t] = {f for f in features(roles, t, names) if ' ' in f and f not in keep}
            self.changes[key] = self.rows[a] ^ self.rows[b]
        self.pool = tuple(sorted(self.changes, key=_token))

    def ask(self, answers):
        current = self.fit(answers).install(self.base) if answers else Guarded(self.base, self.prior)
        seen = set().union(*(self.changes[p] for p in answers))

        def rank(pair):
            left, right = (current.discover(t, self.names) for t in pair)
            duplicate = left is not None and left == right
            return (not duplicate, left != right, -len(self.changes[pair]-seen), _token(pair))

        return min((p for p in self.pool if p not in answers), key=rank, default=None)

    def fit(self, answers):
        if type(answers) is not dict or not answers:
            raise ValueError('expected answers')
        roles = self.base.roles
        positive, negative, predicates = set(), set(), set()
        distractors = Counter()
        lessons = []
        for pair, answer in answers.items():
            if pair not in self.changes or type(answer) is not tuple or len(answer) != 2:
                raise ValueError('unknown contrast or invalid reply')
            text, verb = answer
            if text not in pair:
                raise ValueError('unbound answer')
            other = pair[1] if text == pair[0] else pair[0]
            positive.update(self.rows[text])
            negative.update(self.rows[other])
            lessons.append((text, self.names, verb))
            for word, (left, right, _) in _context(roles, text, self.names):
                cues = (left[2:]+' *', '* '+right[2:])
                (predicates if word == verb else distractors).update(cues)
        # Positive testimony takes priority over an old abstention cue.
        negative.update(self.prior.patterns)
        solo = {k for k, n in distractors.items() if n >= 2}-predicates-self.single
        return Heads(Veto(frozenset(negative-positive)), Veto(frozenset(solo)),
                     Neighbors.fit(roles, lessons))
