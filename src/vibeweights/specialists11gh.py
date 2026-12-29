"""Linear specialists and per-activity routing on an isolated receiver.

The owner supplies authenticated inputs and retains the current snapshot pin.
Learning needs only signed observed feedback, never an expert's examples.
"""
from collections import defaultdict
from dataclasses import dataclass, replace
from hashlib import sha256
import json

UNIT = 1_000_000


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def pin(data):
    return sha256(data).hexdigest()


def name(value):
    if (type(value) is not str or not value or value != value.strip()
            or not value.isprintable()):
        raise ValueError('invalid identifier')
    return value


def vector(x, width=None):
    if (type(x) is not tuple or not x or any(type(i) is not int for i in x)
            or (width is not None and len(x) != width)):
        raise ValueError('invalid coefficient vector')
    return x


def dot(a, b):
    return sum(i*j for i, j in zip(a, b, strict=True))


def rounded(num, den):
    """Integer ratio, nearest with exact halves away from zero."""
    return ((2*abs(num)+den)//(2*den)) * (-1 if num < 0 else 1)


def normalized(values):
    norm = sum(map(abs, values)) or 1
    return tuple(rounded(v*UNIT, norm) for v in values)


def observation(row):
    if type(row) is not tuple or len(row) != 3 or type(row[2]) is not int:
        raise ValueError('invalid observed feedback')
    return name(row[0]), vector(row[1]), row[2]


@dataclass(frozen=True, slots=True)
class Expert:
    source: str
    origin: str
    weights: tuple

    def __post_init__(self):
        name(self.source)
        name(self.origin)
        if (type(self.weights) is not tuple or not self.weights or any(
                type(pair) is not tuple or len(pair) != 2 for pair in self.weights)):
            raise ValueError('empty or mutable expert')
        keys = []
        for word, values in self.weights:
            keys.append(name(word))
            vector(values)
        if keys != sorted(set(keys)):
            raise ValueError('noncanonical expert')

    @classmethod
    def build(cls, source, origin, weights):
        return cls(source, origin, tuple(sorted(weights.items())))

    @classmethod
    def train(cls, source, origin, lessons):
        weights = {}
        for record in lessons:
            word, x, outcome = observation(record)
            current = weights.setdefault(word, [0]*len(x))
            if len(current) != len(x):
                raise ValueError('incompatible training vectors')
            for index, value in enumerate(x):
                current[index] += value*outcome
        return cls.build(source, origin, {k: tuple(v) for k, v in weights.items()})

    def score(self, word, x):
        weights = dict(self.weights).get(name(word))
        if weights is None:
            raise ValueError('unknown activity')
        return dot(weights, vector(x, len(weights)))

    def solve(self, tasks):
        return solve(self.score, tasks)


def solve(score, tasks):
    rows = tuple(tasks)
    if not rows or any(type(r) is not tuple or len(r) != 2 for r in rows):
        raise ValueError('missing or malformed task')
    return tuple(int(score(word, x) < 0) for word, x in rows)


def reliability(local, foreign):
    """Squared positive cosine, dimensionless and scale-invariant."""
    agreement = max(0, dot(local, foreign))
    return rounded(agreement**2*UNIT, dot(local, local)*dot(foreign, foreign) or 1)


def _principal(entries):
    return tuple((w, tuple(v)) for w, v in entries)


def _parse(stored):
    source, origin, weights = stored
    return Expert(source, origin, _principal(weights))


@dataclass(frozen=True, slots=True)
class Team:
    owner: str
    experts: tuple
    local: Expert
    muted: tuple = ()
    erased: tuple = ()
    retired: tuple = ()
    revision: int = 0

    @classmethod
    def build(cls, owner, experts, local):
        return cls(owner, tuple(sorted(experts, key=lambda e: e.source)), local)

    def __post_init__(self):
        name(self.owner)
        if (type(self.experts) is not tuple or type(self.local) is not Expert
                or any(type(e) is not Expert for e in self.experts)
                or type(self.revision) is not int or self.revision < 0):
            raise ValueError('invalid team')
        members = [e.source for e in self.experts]
        if (members != sorted(set(members)) or type(self.retired) is not tuple
                or tuple(sorted(set(map(name, self.retired)))) != self.retired
                or self.local.source in (*members, *self.retired)
                or set(self.retired).intersection(members)):
            raise ValueError('source reused')
        local = dict(self.local.weights)
        items = {(e.source, w): values for e in self.experts for w, values in e.weights}
        for (_, word), values in items.items():
            if word not in local or len(values) != len(local[word]):
                raise ValueError('incompatible feature space')
        for bundle, size in ((self.muted, 2), (self.erased, 3)):
            if type(bundle) is not tuple:
                raise ValueError('mutable restriction')
            for entry in bundle:
                if (type(entry) is not tuple or len(entry) != size
                        or (name(entry[0]), name(entry[1])) not in items):
                    raise ValueError('unknown restriction')
                if size == 3:
                    i = entry[2]
                    values = items[entry[:2]]
                    if type(i) is not int or not 0 <= i < len(values) or values[i]:
                        raise ValueError('invalid weight removal')
            if tuple(sorted(set(bundle))) != bundle:
                raise ValueError('duplicate restriction')

        if self.revision < len(self.muted)+len(self.erased)+len(self.retired):
            raise ValueError('restriction predates revision')

    def learn(self, lessons):
        """Add a fresh local batch. No source-specific history survives."""
        update = Expert.train(self.local.source, self.local.origin, lessons)
        weights = dict(self.local.weights)
        for word, values in update.weights:
            if word not in weights:
                raise ValueError('unknown training activity')
            weights[word] = tuple(a+b for a, b in zip(weights[word], values, strict=True))
        return replace(self, local=Expert.build(self.local.source, self.local.origin, weights),
                       revision=self.revision+1)

    def routes(self, word):
        local = dict(self.local.weights).get(name(word))
        if local is None:
            raise ValueError('unknown activity')
        active = []
        for expert in self.experts:
            values = dict(expert.weights).get(word)
            if values is not None and (expert.source, word) not in self.muted:
                active.append((expert, values, reliability(local, values)))
        return tuple(active)

    def coefficients(self, word, *, group=True):
        if type(group) is not bool:
            raise ValueError('invalid grouping')
        groups = defaultdict(list)
        for e, values, trust in self.routes(word):
            groups[e.origin if group else e.source].append((normalized(values), trust))
        own = normalized(dict(self.local.weights)[word])
        # Each provenance family has one share independent of replica count.
        result = [rounded(x, 4) for x in own]
        for rows in groups.values():
            for i in range(len(own)):
                result[i] += rounded(sum(v[i]*t for v, t in rows), UNIT*len(rows))
        return tuple(result)

    def score(self, word, x):
        return dot(self.coefficients(word), vector(x))

    def solve(self, tasks):
        # Resolve the current routes once per activity of this request.
        current = {}
        def lookup(word, x):
            if name(word) not in current:
                current[word] = self.coefficients(word)
            return dot(current[word], vector(x))
        return solve(lookup, tasks)

    def _find(self, source, word):
        for expert in self.experts:
            if expert.source == name(source) and name(word) in dict(expert.weights):
                return expert
        raise ValueError('missing source or activity')

    def remove_weight(self, source, word, index):
        old = self._find(source, word)
        values = dict(old.weights)
        vector_ = values[word]
        if type(index) is not int or not 0 <= index < len(vector_):
            raise ValueError('weight outside feature space')
        values[word] = vector_[:index]+(0,)+vector_[index+1:]
        new = Expert.build(source, old.origin, values)
        experts = tuple(new if e.source == source else e for e in self.experts)
        return replace(self, experts=experts, revision=self.revision+1,
                       erased=tuple(sorted((*self.erased, (source, word, index)))))

    def remove_role(self, source, word):
        self._find(source, word)
        return replace(self, muted=tuple(sorted((*self.muted, (source, word)))),
                       revision=self.revision+1)

    def remove_source(self, source):
        experts = tuple(e for e in self.experts if e.source != name(source))
        if len(experts) == len(self.experts):
            raise ValueError('missing source')
        return replace(self, experts=experts, revision=self.revision+1,
                       muted=tuple(t for t in self.muted if t[0] != source),
                       erased=tuple(t for t in self.erased if t[0] != source),
                       retired=tuple(sorted((*self.retired, source))))

    def pack(self):
        def row(e):
            return e.source, e.origin, e.weights
        return wire(['gh-1', self.owner, list(map(row, self.experts)), row(self.local),
                     self.muted, self.erased, self.retired, self.revision])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed team')
        try:
            _, owner, experts, local, muted, erased, retired, revision = json.loads(raw)
            team = cls(owner, tuple(map(_parse, experts)), _parse(local), tuple(map(tuple, muted)),
                       tuple(map(tuple, erased)), tuple(retired), revision)
        except (TypeError, ValueError, KeyError) as err:
            raise ValueError('invalid team') from err
        if team.pack() != raw:
            raise ValueError('noncanonical team')
        return team
