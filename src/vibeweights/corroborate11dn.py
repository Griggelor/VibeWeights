"""Local, immutable testimony for host-defined questions within one world.

The host binds source identities, complete root sets, unique question IDs
and the current snapshot pin. Disjoint declarations cannot prove independence
or truth. Event order is part of the history, including withdrawals.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from types import MappingProxyType

from .environment import identifier
from .tensor11cn import parse_json


_SCHEMA = '11dn-1'
_MAX_EVENTS = 65536
_MAX_ROOTS = 65536  # Total root references across the inventory.
_MAX_BYTES = 32 << 20  # Includes maximum-length IDs and 64-bit revisions.


def _name(value):
    if type(value) is not str:
        raise ValueError('expected identifier')
    return identifier(value)


@dataclass(frozen=True, slots=True, init=False)
class Ledger:
    scope: str
    origins: MappingProxyType
    _history: tuple

    def __init__(self, scope: str, origins: dict[str, tuple[str, ...]]):
        if type(origins) is not dict or len(origins) > 4096:
            raise ValueError('invalid source inventory')
        groups = {}
        count = 0
        for source, roots in origins.items():
            if type(roots) is not tuple or not roots:
                raise ValueError('expected nonempty tuple of observation roots')
            count += len(roots)
            if count > _MAX_ROOTS:
                raise ValueError('excessive observation roots')
            group = frozenset(map(_name, roots))
            if len(group) != len(roots):
                raise ValueError('duplicate observation root')
            groups[_name(source)] = group
        object.__setattr__(self, 'scope', _name(scope))
        object.__setattr__(self, 'origins', MappingProxyType(groups))
        object.__setattr__(self, '_history', ())

    def _snapshot(self, history):
        child = object.__new__(Ledger)
        object.__setattr__(child, 'scope', self.scope)
        object.__setattr__(child, 'origins', self.origins)
        object.__setattr__(child, '_history', history)
        return child

    def _check(self, source, key, revision, value):
        if _name(source) not in self.origins:
            raise ValueError('unknown source')
        _name(key)
        if type(revision) is not int or not 0 < revision < 2**64:
            raise ValueError('expected positive uint64 revision')
        if value is not None and type(value) is not bool:
            raise ValueError('invalid testimony')

    def _append(self, scope, source, key, revision, value):
        if _name(scope) != self.scope or len(self._history) >= _MAX_EVENTS:
            raise ValueError('scope mismatch or full ledger')
        self._check(source, key, revision, value)
        for who, subject, previous, _ in reversed(self._history):
            if source == who and key == subject:
                if revision <= previous:
                    raise ValueError('stale revision')
                break
        return self._snapshot(self._history + ((source, key, revision, value),))

    def tell(self, scope, source, key, value, revision):
        if value is None:
            raise ValueError('use withdraw for tombstones')
        return self._append(scope, source, key, revision, value)

    def withdraw(self, scope, source, key, revision):
        """Fence off older testimony even if it has yet to arrive."""
        return self._append(scope, source, key, revision, None)

    def latest(self, source, key) -> bool | None:
        """A tombstone and a missing statement both withhold consent."""
        if _name(source) not in self.origins:
            raise ValueError('unknown source')
        _name(key)
        for who, subject, _, value in reversed(self._history):
            if source == who and subject == key:
                return value
        return None

    def resolve(self, key) -> bool | None:
        _name(key)
        latest = {}
        for source, subject, _, value in self._history:
            if key == subject:
                latest[source] = value
        active = [self.origins[s] for s, v in latest.items() if v is not None]
        answers = set(latest.values()) - {None}
        if len(answers) == 1 and any(a.isdisjoint(b) for a, b in combinations(active, 2)):
            return answers.pop()
        return None

    def pack(self):
        roots = {s: sorted(group) for s, group in self.origins.items()}
        data = dict(schema=_SCHEMA, scope=self.scope, origins=roots, history=self._history)
        return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def load(cls, path, pin):
        path = Path(path)
        if type(pin) is not str or path.is_symlink() or not path.is_file():
            raise ValueError('expected local file and SHA256')
        with path.open('rb') as f:
            raw = f.read(_MAX_BYTES + 1)
        if len(raw) > _MAX_BYTES or sha256(raw).hexdigest() != pin:
            raise ValueError('oversized or unverified ledger')
        try:
            data = parse_json(raw)
        except RecursionError as exc:
            raise ValueError('excessive nesting') from exc
        if (set(data) != {'schema', 'scope', 'origins', 'history'} or data['schema'] != _SCHEMA
                or type(data['history']) is not list or len(data['history']) > _MAX_EVENTS
                or type(data['origins']) is not dict
                or any(type(group) is not list for group in data['origins'].values())):
            raise ValueError('invalid ledger')
        base = cls(data['scope'], {s: tuple(group) for s, group in data['origins'].items()})
        revisions = {}
        for row in data['history']:
            if type(row) is not list or len(row) != 4:
                raise ValueError('invalid event')
            base._check(*row)
            source, key, revision, _ = row
            if revision <= revisions.get((source, key), 0):
                raise ValueError('stale revision')
            revisions[source, key] = revision
        result = base._snapshot(tuple(map(tuple, data['history'])))
        if result.pack() != raw:
            raise ValueError('noncanonical ledger')
        return result
