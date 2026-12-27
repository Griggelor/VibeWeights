"""Active context tuition. Only the teacher can assert a word meaning.

The optional numerical expert ranks requests, never answers them. The serving
artifact is an ordinary EH Router and contains no query pool, teacher or donor.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random

import numpy as np

from .world11eh import INQUIRY_HAZARDS, Router, denial, tokens


@dataclass(frozen=True, slots=True)
class Question:
    kind: str
    item: str
    hypothesis: str | None = None


@dataclass(frozen=True, slots=True)
class Receipt:
    question: Question
    answer: str | bool | None
    sent: int
    received: int


def priorities(seed, words, matrix):
    """Cosine separation from the other seed classes, using only training words."""
    router = Router.fit(seed)
    x = np.asarray(matrix)
    if (type(words) is not tuple or not words or not all(type(w) is str and
            tokens(w) == {w} for w in words) or tuple(sorted(set(words))) != words
            or x.ndim != 2 or not x.shape[1] or len(x) != len(words)
            or x.dtype.kind not in 'iuf' or not np.isfinite(x).all()):
        raise ValueError('invalid numerical inventory')
    from .axis11eh3 import normalized
    anchors = defaultdict(list)
    ids = {w: i for i, w in enumerate(words)}
    for w, label, n in router.weights:
        if n >= 2:
            if w not in ids:
                raise ValueError('missing seed vector')
            anchors[label].append(ids[w])
    if set(anchors) != set(router.labels):
        raise ValueError('unrepresented class')
    x = x.astype(np.float64)
    x = normalized(x-x.mean(axis=0))
    centers = normalized(np.array([x[anchors[k]].mean(axis=0) for k in router.labels]))
    scores = np.sort(x @ centers.T, axis=1)
    margin = np.rint(1000 * (scores[:, -1]-scores[:, -2])).astype(int)
    return dict(zip(words, map(int, margin), strict=True))


class Inquiry:
    """One local session. Offers and the seed are public, answers are not."""

    def __init__(self, seed, offers, *, confirm=False):
        if type(confirm) is not bool:
            raise ValueError('invalid confirmation policy')
        self._confirm = confirm
        seed = tuple(seed)
        if (isinstance(offers, (str, bytes)) or any(type(row) not in (tuple, list)
                or len(row) != 2 or tokens(row[0]) & INQUIRY_HAZARDS for row in seed)):
            raise ValueError('expected labelled seed and distinct affirmative offers')
        self.seed = tuple((text, label) for text, label in seed)
        self.initial = Router.fit(self.seed)
        if set(self.initial.labels) & {'unknown', 'ambiguous'}:
            raise ValueError('reserved teacher outcome')
        self.bags = {}
        seen = {tokens(t) for t, _ in self.seed}
        for text in offers:
            bag = tokens(text)
            if bag in seen or bag & INQUIRY_HAZARDS:
                raise ValueError('repeated or unsafe offer')
            self.bags[text] = bag
            seen.add(bag)
        self.words = tuple(sorted(set().union(*self.bags.values())))
        self._log = []
        self._full = {}
        self._word = {}
        self._pending = None
        self._rebuild()

    @property
    def log(self):
        return tuple(self._log)

    def _rebuild(self):
        counts = defaultdict(Counter)
        for text, label in (*self.seed, *self._full.items()):
            if label in self.initial.labels:
                for w in tokens(text):
                    counts[w][label] += 1
        self.support = counts
        rows = []
        anchors = {w for w, _, n in self.initial.weights if n >= 2}
        for w in sorted(set(counts) | set(self._word)):
            votes = counts.get(w, {})
            if w in self._word:
                # A word-level statement is stronger than repeating a context.
                # A declined hypothesis cannot be used to infer another class.
                label = self._word[w]
                if label in self.initial.labels and not set(votes) - {label}:
                    rows.append((w, label, max(2, votes.get(label, 0))))
            elif len(votes) == 1 and (not self._confirm or w in anchors):
                rows.append((w, *next(iter(votes.items()))))
        blocked = tuple(sorted(denial(self.bags[s]) for s, y in self._full.items()
                               if y not in self.initial.labels))
        self.router = Router(self.initial.labels, tuple(rows), blocked)

    def gaps(self):
        """Detect absence and competing meanings without reference labels."""
        return {s: path for s in self.bags if s not in self._full
                for _, path in [self.router.route(s)] if path != 'selected'}

    def cost(self, q):
        size = len(self.bags) if q.kind == 'scene' else len(self.words)
        return 2 + (size-1).bit_length(), (1 if q.kind == 'counter' else
                                           (len(self.initial.labels)+1).bit_length())

    def _options(self, hints):
        gaps = self.gaps()
        coverage = Counter(w for t in gaps for w in self.bags[t])
        anchors = {w for w, _, n in self.initial.weights if n >= 2}
        # Estimate word yield online. Use length similarity as a replaceable
        # prior, then condition on successes AND failures from this session.
        history = [(w, True) for w in sorted(anchors)]
        history += [(w, y in self.initial.labels) for w, y in self._word.items()]
        for w in sorted(coverage):
            if w in self._word or w in anchors:
                continue
            votes = self.support.get(w, {})
            if len(votes) == 1:
                q = Question('counter', w, next(iter(votes)))
            else:
                q = Question('word', w)
            positive = total = 0.
            for old, success in history:
                similarity = 1/(1+abs(len(old)-len(w)))**2
                positive += similarity * success
                total += similarity
            posterior = (positive + 0.25)/(total + 1)
            # Avoid repeatedly spending the budget on ubiquitous function words.
            spread = coverage[w]/len(gaps)
            utility = coverage[w] * (1-spread) * posterior
            if hints is not None:
                utility *= 1 + hints[w]/100
            yield q, utility
        for text in sorted(gaps):
            # A second confirming scene can unlock an entire set of words.
            # A first scene offers weaker evidence for a later follow-up.
            value = 0.
            for w in sorted(self.bags[text]):
                if w in self._word or w in anchors:
                    continue
                votes = self.support.get(w, {})
                if len(votes) < 2:
                    value += (coverage[w]-1) * (1 if votes else .25)
            cost_factor = 2 if self._confirm else 1
            yield Question('scene', text), (1+value)/(cost_factor*len(self.bags[text]))

    def next_question(self, policy='active', *, remaining=None, rng=None, hints=None):
        """Reserve one eligible request. No second choice before a reply."""
        if self._pending is not None:
            raise ValueError('unanswered request')
        if remaining is not None and (type(remaining) is not int or remaining < 0):
            raise ValueError('invalid remaining bits')
        if hints is not None and (policy != 'active' or type(hints) is not dict or
                not set(self.words) <= hints.keys() or
                not all(type(v) is int and 0 <= v <= 2000 for v in hints.values())):
            raise ValueError('invalid priority inventory')

        def fits(q):
            return remaining is None or sum(self.cost(q)) <= remaining

        if policy == 'active':
            pool = [(q, u/sum(self.cost(q))) for q, u in self._options(hints) if fits(q)]
            if not pool:
                return None
            # Canonical ties; independent of dict/hash order.
            q = min(pool, key=lambda p: (-p[1], p[0].kind, p[0].item))[0]
        elif policy in ('frequent', 'random_word'):
            coverage = Counter(w for t in self.gaps() for w in self.bags[t] if w not in self._word)
            pool = [Question('word', w) for w in sorted(coverage)]
            if not pool or not fits(pool[0]):
                return None
            if policy == 'frequent':
                q = max(pool, key=lambda x: coverage[x.item])
            elif isinstance(rng, Random):
                q = rng.choice(pool)
            else:
                raise ValueError('explicit random generator required')
        elif policy in ('direct', 'uncertain', 'random'):
            pool = [Question('scene', t) for t in self.bags if t not in self._full]
            if not pool or not fits(pool[0]):
                return None
            if policy == 'uncertain':
                def margin(q):
                    votes = Counter()
                    for w in self.bags[q.item]:
                        votes.update(self.support.get(w, {}))
                    scores = sorted(votes.values(), reverse=True) + [0, 0]
                    return (scores[0]-scores[1])/(1+sum(scores))
                q = min(pool, key=margin)
            elif policy == 'random':
                if not isinstance(rng, Random):
                    raise ValueError('explicit random generator required')
                q = rng.choice(pool)
            else:
                q = pool[0]
        else:
            raise ValueError('unknown policy')
        self._pending = q
        return q

    def answer(self, q, reply):
        if self._pending is None or q is not self._pending:
            raise ValueError('unissued or stale question')
        if q.kind == 'counter':
            if type(reply) is not bool:
                raise ValueError('expected definite confirmation or refusal')
            label = q.hypothesis if reply else None
        else:
            if type(reply) is not str or reply not in (*self.initial.labels, 'unknown', 'ambiguous'):
                raise ValueError('invalid outcome')
            label = reply
        destination = self._full if q.kind == 'scene' else self._word
        destination[q.item] = label
        try:
            self._rebuild()
        except ValueError:
            del destination[q.item]
            self._rebuild()
            raise
        self._log.append(Receipt(q, reply, *self.cost(q)))
        self._pending = None
