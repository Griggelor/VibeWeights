"""Portable linear inference head. Loading and using it requires only stdlib."""
from dataclasses import dataclass
from hashlib import sha256
import json


def pin(raw):
    return sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _word(word):
    if (type(word) is not str or not word or word.strip() != word or not word.isprintable()):
        raise ValueError('invalid activity')
    return word


def _vector(x):
    if type(x) is not tuple or not x or any(type(i) is not int for i in x):
        raise ValueError('invalid vector')
    return x


@dataclass(frozen=True, slots=True)
class Head:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or not self.weights or any(
                type(pair) is not tuple or len(pair) != 2 for pair in self.weights)):
            raise ValueError('invalid head')
        keys = []
        for word, values in self.weights:
            keys.append(_word(word))
            _vector(values)
        if keys != sorted(set(keys)):
            raise ValueError('noncanonical activities')

    @classmethod
    def build(cls, weights):
        return cls(tuple(sorted(weights.items())))

    def pack(self):
        return wire(['gm-linear-1', self.weights])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed head')
        try:
            _, rows = json.loads(raw)
            result = cls(tuple((key, tuple(values)) for key, values in rows))
        except (ValueError, TypeError) as err:
            raise ValueError('invalid head') from err
        if result.pack() != raw:
            raise ValueError('noncanonical head')
        return result

    def score(self, word, x):
        values = dict(self.weights).get(_word(word))
        if not values:
            raise ValueError('unknown activity')
        return sum(a*b for a, b in zip(values, _vector(x), strict=True))

    def solve(self, tasks):
        records = tuple(tasks)
        if not records or any(type(r) is not tuple or len(r) != 2 for r in records):
            raise ValueError('invalid tasks')
        return tuple(int(self.score(w, x) < 0) for w, x in records)


def fuse(state):
    """Compile the receiver. The inference process never imports these classes."""
    from .specialists11gh import Expert, Team
    if type(state) is Team:
        return Head.build({w: state.coefficients(w) for w, _ in state.local.weights})
    if type(state) is Expert:
        return Head(state.weights)
    raise ValueError('expected a GH receiver or expert')


def approval(state, source, origin, words, packet):
    """External host binds one exact delivery to the current receiver."""
    if type(packet) is not bytes:
        raise ValueError('invalid delivery')
    return pin(wire(['gm-import-1', pin(state.pack()), source, origin, words, pin(packet)]))


def install(state, source, origin, words, packet, expected):
    from .specialists11gh import Expert, Team
    if (type(state) is not Team or type(words) is not tuple
            or expected != approval(state, source, origin, words, packet)):
        raise ValueError('unconfirmed delivery')
    head = Head.restore(packet, pin(packet))
    if tuple(w for w, _ in head.weights) != words:
        raise ValueError('wrong scope')
    expert = Expert(source, origin, head.weights)
    members = tuple(sorted((*state.experts, expert), key=lambda e: e.source))
    return Team(state.owner, members, state.local, state.muted, state.erased,
                state.retired, state.revision+1)
