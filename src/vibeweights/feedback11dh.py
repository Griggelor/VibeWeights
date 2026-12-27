"""Immutable local snapshots of simulated testimony about ordered verb pairs.

The host pins the current snapshot digest and defines source independence.
There is no network, source authentication, revision merge or replay log.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

from .environment import identifier
from .tensor11cn import parse_json


_SCHEMA = '11dh-1'
_MAX_SOURCES = 4096
_MAX_VOTES = 65536
_MAX_BYTES = 20 << 20  # Includes maximum-length ASCII identifiers and pairs.


def _name(value):
    if type(value) is not str:
        raise ValueError('expected identifier')
    return identifier(value)


def _pair(value):
    if (type(value) is not tuple or len(value) != 2
            or any(type(w) is not str or not re.fullmatch('[a-z]{1,64}', w) for w in value)
            or value[0] == value[1]):
        raise ValueError('expected two distinct lowercase verbs')
    return value


@dataclass(frozen=True, slots=True, init=False)
class Book:
    scope: str
    sources: MappingProxyType
    _votes: MappingProxyType

    def __init__(self, scope, sources):
        if type(sources) is not dict or len(sources) > _MAX_SOURCES:
            raise ValueError('invalid source inventory')
        groups = {_name(k): _name(v) for k, v in sources.items()}
        object.__setattr__(self, 'scope', _name(scope))
        object.__setattr__(self, 'sources', MappingProxyType(groups))
        object.__setattr__(self, '_votes', MappingProxyType({}))

    def _key(self, scope, source, pair):
        if _name(scope) != self.scope or _name(source) not in self.sources:
            raise ValueError('unknown source or scope mismatch')
        return (_pair(pair), source)

    def _updated(self, votes):
        child = Book(self.scope, dict(self.sources))
        object.__setattr__(child, '_votes', MappingProxyType(votes))
        return child

    def tell(self, scope, source, pair, verdict):
        key = self._key(scope, source, pair)
        if type(verdict) is not bool or key in self._votes or len(self._votes) >= _MAX_VOTES:
            raise ValueError('invalid, duplicate or excessive testimony')
        return self._updated({**self._votes, key: verdict})

    def withdraw(self, scope, source, pair):
        key = self._key(scope, source, pair)
        if key not in self._votes:
            raise ValueError('no active testimony')
        votes = dict(self._votes)
        del votes[key]
        return self._updated(votes)

    def resolve(self, pair):
        """Any dissent blocks release, even within a single origin group."""
        _pair(pair)
        groups = set()
        result = None
        for (subject, source), verdict in self._votes.items():
            if subject == pair:
                if result is not None and result != verdict:
                    return None
                groups.add(self.sources[source])
                result = verdict
        return result if len(groups) >= 2 else None

    def pack(self):
        rows = [[*pair, source, value] for (pair, source), value in sorted(self._votes.items())]
        data = dict(schema=_SCHEMA, scope=self.scope, sources=dict(self.sources), votes=rows)
        return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def load(cls, path, digest):
        path = Path(path)
        if (type(digest) is not str or not re.fullmatch('[a-f0-9]{64}', digest)
                or path.is_symlink() or not path.is_file()):
            raise ValueError('expected local file and SHA256')
        with path.open('rb') as f:
            raw = f.read(_MAX_BYTES + 1)
        if len(raw) > _MAX_BYTES or sha256(raw).hexdigest() != digest:
            raise ValueError('oversized or unverified testimony')
        try:
            data = parse_json(raw)
        except RecursionError as exc:
            raise ValueError('excessive nesting') from exc
        if (set(data) != {'schema', 'scope', 'sources', 'votes'} or data['schema'] != _SCHEMA
                or type(data['votes']) is not list or len(data['votes']) > _MAX_VOTES):
            raise ValueError('invalid testimony snapshot')
        base = cls(data['scope'], data['sources'])
        votes = {}
        for row in data['votes']:
            if type(row) is not list or len(row) != 4 or type(row[3]) is not bool:
                raise ValueError('invalid testimony row')
            key = base._key(base.scope, row[2], (row[0], row[1]))
            if key in votes:
                raise ValueError('duplicate active testimony')
            votes[key] = row[3]
        result = base._updated(votes)
        if result.pack() != raw:
            raise ValueError('noncanonical testimony snapshot')
        return result
