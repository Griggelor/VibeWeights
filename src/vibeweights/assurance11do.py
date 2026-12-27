"""Learn a reversible abstention policy from occasional explicit judgements."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

from .reader11dm import Decision, Reader, screen
from .roles11dg import RoleReader, _sentence
from .tensor11cn import parse_json


def features(roles, text, names):
    parsed = _sentence(text, names)
    if not isinstance(roles, RoleReader) or parsed is None:
        raise ValueError('bad lesson')
    tokens = ['^']
    for w in parsed[0]:
        if w in names:
            token = '#'
        elif w.islower() and w[-1] in roles.endings and w not in roles.background:
            token = '*'
        else:
            token = w.lower()
        tokens.append(token)
    tokens.append('$')
    return frozenset(' '.join(tokens[i:i+k]) for k in (1, 2, 3)
                     for i in range(len(tokens)-k+1))


_LIMIT = 1 << 20


@dataclass(frozen=True, slots=True)
class Veto:
    patterns: frozenset = frozenset()

    def __post_init__(self):
        if type(self.patterns) is not frozenset or any(
                type(k) is not str or not re.fullmatch(r'[a-z*#^$]+( [a-z*#^$]+){0,2}', k)
                for k in self.patterns):
            raise ValueError('expected immutable n-grams')

    def pack(self):
        blob = json.dumps(dict(schema='vw-do-1', patterns=sorted(self.patterns)),
                          separators=(',', ':')).encode()
        if len(blob) > _LIMIT:
            raise ValueError('head exceeds size limit')
        return blob

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            blob = f.read(_LIMIT+1)
        if len(blob) > _LIMIT or sha256(blob).hexdigest() != digest:
            raise ValueError('unverified head')
        data = parse_json(blob)
        if (type(data) is not dict or type(data.get('patterns')) is not list
                or any(type(v) is not str for v in data['patterns'])):
            raise ValueError('invalid patterns')
        head = cls(frozenset(data['patterns']))
        if head.pack() != blob:
            raise ValueError('noncanonical head')
        return head


@dataclass(frozen=True, slots=True)
class Guarded:
    reader: Reader
    veto: Veto
    solo: Veto = Veto()

    def __post_init__(self):
        if type(self.reader) is not Reader or type(self.veto) is not Veto or type(self.solo) is not Veto:
            raise ValueError('incompatible head')

    def read(self, text, names):
        if (self.veto.patterns or self.solo.patterns) and screen(text, names) is None:
            roles = self.reader.roles
            cues = features(roles, text, names)
            if self.veto.patterns & cues:
                return Decision(None, 'learned')
            if self.solo.patterns & cues:
                count = sum(w.islower() and w[-1] in roles.endings and w not in roles.background
                            for w in text.split())
                if count == 1:
                    return Decision(None, 'distractor')
        return self.reader.read(text, names)

    def discover(self, text, names):
        return self.read(text, names).event


class Inquiry:
    """No access to lesson answers beyond the history supplied by the host."""

    def __init__(self, reader, protected, pool, names):
        if type(reader) is not Reader or reader.choice is not None or reader.lesson is not None:
            raise ValueError('expected unassisted reader')
        self.reader = reader
        self.names = names
        keep = set()
        for text, pair in protected:
            keep.update(features(reader.roles, text, pair))
        if not keep:
            raise ValueError('missing anchors')
        offers = tuple(pool)
        # A single word can occur in too many unrelated assertions.
        self.rows = {t: {f for f in features(reader.roles, t, names)-keep if " " in f}
                     for t in offers}
        if len(self.rows) != len(offers):
            raise ValueError('repeated offer')
        self.support = Counter(f for row in self.rows.values() for f in row)

    def _divide(self, answers):
        if (type(answers) is not dict or any(t not in self.rows or type(v) is not bool
                                             for t, v in answers.items())):
            raise ValueError('unexpected answer')
        protected = set().union(*(self.rows[t] for t, ok in answers.items() if ok))
        return {t: row-protected for t, row in self.rows.items()}

    def fit(self, answers):
        rows = self._divide(answers)
        pending = [rows[t] for t, ok in answers.items() if not ok and rows[t]]
        veto = set()
        while pending:
            counts = Counter(k for row in pending for k in row)
            best = min(counts, key=lambda k: (-counts[k], -self.support[k], len(k.split()), k))
            veto.add(best)
            pending = [row for row in pending if best not in row]
        return Veto(frozenset(veto))

    def ask(self, answers):
        rows = self._divide(answers)
        head = Guarded(self.reader, self.fit(answers))
        support = Counter(k for t, row in rows.items() if t not in answers for k in row)

        def rank(t):
            row = rows[t]
            value = sum((support[k]-1)**2 for k in row)/max(1, len(row))
            return (head.discover(t, self.names) is None, -value, sha256(t.encode()).digest())

        return min((t for t in rows if t not in answers), key=rank, default=None)
