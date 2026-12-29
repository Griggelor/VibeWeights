"""Reversible, per-activity import on a disposable FT receiver.

A trusted lab host vouches for the current snapshot, opaque source revision
and each new local batch. Only a folded FZ head leaves the receiver at use time.
"""
from collections import Counter
from dataclasses import dataclass, replace
import json

from . import partial11fz as fz
from .assess11fa import encode, pin
from .local11gd import TIMES, UNIT, WORDS, observed

# Eight uniform explorations per activity. 2*sum/8 estimates the payoff gap.
# Each of two sources contributes half of this estimate at full strength.
HALF = UNIT // 16


def _words(words):
    if (type(words) is not tuple or not words
            or any(type(w) is not str or w not in WORDS for w in words)
            or len(set(words)) != len(words)):
        raise ValueError('invalid activity order')


def _weight(value):
    # No single ±2 return exists. The first step down from eight 3s
    # replaces one with a 1, so ±23 is unreachable.
    if type(value) is not int or abs(value) > 24 or abs(value) == 23:
        raise ValueError('invalid signed FT sum')
    return value


def wire(weights, words):
    """Fixed two-byte records, read only the requested donor weights."""
    _words(words)
    return bytes(x for w in words for x in (WORDS.index(w), 24 + _weight(weights[w])))


def decode(raw, words):
    _words(words)
    if type(raw) is not bytes or len(raw) != 2 * len(words):
        raise ValueError('wrong delivery size')
    if raw[::2] != bytes(WORDS.index(w) for w in words):
        raise ValueError('different activity order')
    return tuple(_weight(v - 24) for v in raw[1::2])


def ballot(block):
    """Only nonzero returns reveal which action had the three applications."""
    if type(block) is not tuple or len(block) != 8:
        raise ValueError('incomplete local feedback')
    votes, counts = Counter(), Counter()
    for row in block:
        if type(row) is not tuple or len(row) != 3:
            raise ValueError('invalid evidence row')
        word, _, sign, reward = observed(*row)
        if row[0] != word + ' ' + TIMES[WORDS.index(word)//2]:
            raise ValueError('unexpected learning pair')
        counts[word] += 1
        if reward:
            votes[word] += sign * (reward - 2)
    if any(counts[w] != 2 for w in WORDS):
        raise ValueError('unbalanced local feedback')
    return votes


def _identity(source, word):
    if (type(source) is not str or not source or not source.isprintable()
            or source.strip() != source
            or type(word) is not str or word not in WORDS):
        raise ValueError('unknown source or activity')


@dataclass(frozen=True, slots=True)
class Receiver:
    owner: str
    local: tuple
    # (source revision, activity, delivered integer, net agreement)
    entries: tuple = ()
    retired: tuple = ()
    stage: int = 0
    history: str = ''

    def __post_init__(self):
        if (type(self.owner) is not str or not self.owner
                or type(self.local) is not tuple or any(
                    type(p) is not tuple or len(p) != 2 or type(p[0]) is not str
                    or type(p[1]) is not int for p in self.local)
                or tuple(w for w, _ in self.local) != tuple(sorted(WORDS))):
            raise ValueError('invalid local GD head')
        if (type(self.stage) is not int or self.stage < 0
                or type(self.history) is not str
                or len(self.history) != (64 if self.stage else 0)
                or any(c not in '0123456789abcdef' for c in self.history)):
            raise ValueError('invalid local revision')
        for items, size in ((self.entries, 4), (self.retired, 2)):
            if (type(items) is not tuple
                    or any(type(i) is not tuple or len(i) != size for i in items)):
                raise ValueError('mutable or malformed import')
            for entry in items:
                _identity(*entry[:2])
        shared = {}
        for _, word, weight, net in self.entries:
            _weight(weight)
            if (type(net) is not int or not 0 <= net <= 2*self.stage
                    or (not weight and net)):
                raise ValueError('inconsistent feedback')
            # Active entries for one word have seen exactly the same ballots.
            if weight:
                evidence = net if weight > 0 else -net
                if shared.setdefault(word, evidence) != evidence:
                    raise ValueError('incompatible evidence for the same activity')
        keys = tuple(item[:2] for item in self.entries) + self.retired
        if (len(set(keys)) != len(keys) or tuple(sorted(self.entries)) != self.entries
                or tuple(sorted(self.retired)) != self.retired):
            raise ValueError('duplicate or noncanonical import')

    def pack(self):
        return encode(['ge-1', self.owner, self.local, self.entries, self.retired,
                       self.stage, self.history])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed snapshot')
        try:
            _, name, local, live, retired, stage, history = json.loads(raw)
            rows = [tuple(map(tuple, values)) for values in (local, live, retired)]
            result = cls(name, *rows, stage, history)
        except (TypeError, ValueError) as err:
            raise ValueError('invalid receiver') from err
        if result.pack() != raw:
            raise ValueError('noncanonical snapshot')
        return result

    def approve(self, event, *args):
        return pin(encode(['ge-approval-1', pin(self.pack()), event, args]))

    def receive(self, source, words, packet, expected):
        values = decode(packet, words)
        _identity(source, words[0])
        if (self.stage or any(r[0] == source for r in self.entries + self.retired)
                or expected != self.approve('receive', source, words, packet.hex())):
            raise ValueError('unconfirmed, repeated or late source revision')
        extra = tuple((source, w, v, 0) for w, v in zip(words, values, strict=True))
        return replace(self, entries=tuple(sorted(self.entries + extra)))

    def advance(self, local, block, expected):
        votes = ballot(block)
        approval = self.approve('advance', local, block)
        if approval != expected:
            raise ValueError('unconfirmed local feedback')
        kept, revoked = [], list(self.retired)
        for source, word, weight, balance in self.entries:
            new = balance + votes[word] * ((weight > 0) - (weight < 0))
            if new < 0:
                revoked.append((source, word))
            else:
                kept.append((source, word, weight, new))
        return replace(self, local=local, entries=tuple(kept), retired=tuple(sorted(revoked)),
                       stage=self.stage + 1, history=approval)

    def withdraw(self, source, word):
        _identity(source, word)
        key = source, word
        kept = tuple(e for e in self.entries if e[:2] != key)
        if kept == self.entries:
            raise ValueError('inactive contribution')
        return replace(self, entries=kept, retired=tuple(sorted((*self.retired, key))))

    def scales(self):
        return {(s, w): 1 + int(net > 0) for s, w, _, net in self.entries}

    def head(self):
        # Rounding per import or after subtraction could lose a local bit.
        scores = dict(self.local)
        scales = self.scales()
        for source, word, weight, _ in self.entries:
            scores[word] += weight * HALF * scales[source, word]
        return fz.Receiver(fz.rows(scores)).head()
