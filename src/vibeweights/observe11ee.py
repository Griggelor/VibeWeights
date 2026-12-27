"""Optional comparison with one host-designated, structured observation stream.

The host owns the source identity, complete roots, incident identifiers and
current pin. A matching record is a necessary condition, never a validator.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path
import re

from .concord11ds import PairGate
from .corroborate11dn import Ledger, _name
from .open11df import _verb
from .tensor11cn import parse_json


def _event(value):
    return (type(value) is tuple and len(value) == 3 and _verb(value[1])
            and all(type(x) is str and re.fullmatch('[A-Za-z]{1,64}', x)
                    for x in (value[0], value[2])) and value[0] != value[2])


@dataclass(frozen=True, slots=True)
class Observations:
    """One immutable stream. Corrections supersede the entire incident, not one event."""
    scope: str
    source: str
    roots: tuple
    history: tuple = ()

    def __post_init__(self):
        _name(self.source)
        Ledger(self.scope, {self.source: self.roots})
        if type(self.history) is not tuple or len(self.history) > 65536:
            raise ValueError('invalid history')
        last = {}
        for row in self.history:
            if type(row) is not tuple or len(row) != 3:
                raise ValueError('invalid observation')
            incident, revision, event = row
            _name(incident)
            if type(revision) is not int or not last.get(incident, 0) < revision < 2**64:
                raise ValueError('invalid or stale observation revision')
            if event is not None and not _event(event):
                raise ValueError('invalid directed event')
            last[incident] = revision

    def record(self, scope, incident, revision, event):
        """Use None for a withdrawal, including before any positive record."""
        if _name(scope) != self.scope:
            raise ValueError('wrong world')
        return replace(self, history=self.history + ((incident, revision, event),))

    def latest(self, incident):
        _name(incident)
        return next((event for key, _, event in reversed(self.history) if key == incident), None)

    def pack(self):
        data = dict(schema='11ee-1', scope=self.scope, source=self.source,
                    roots=self.roots, history=self.history)
        return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def load(cls, path, pin):
        path = Path(path)
        if path.is_symlink() or not path.is_file() or type(pin) is not str:
            raise ValueError('expected pinned regular file')
        limit = 40 << 20
        with path.open('rb') as f:
            raw = f.read(limit + 1)
        if len(raw) > limit or sha256(raw).hexdigest() != pin:
            raise ValueError('oversized or unverified stream')
        try:
            data = parse_json(raw)
            if (data.get('schema') != '11ee-1' or type(data.get('roots')) is not list
                    or type(data.get('history')) is not list or len(data['history']) > 65536):
                raise ValueError('invalid stream')
            rows = []
            for row in data['history']:
                if (type(row) is not list or len(row) != 3
                        or row[2] is not None and type(row[2]) is not list):
                    raise ValueError('invalid row')
                rows.append((row[0], row[1], None if row[2] is None else tuple(row[2])))
            result = cls(data['scope'], data['source'], tuple(data['roots']), tuple(rows))
        except (KeyError, RecursionError) as exc:
            raise ValueError('malformed stream') from exc
        if result.pack() != raw:
            raise ValueError('noncanonical stream')
        return result


@dataclass(frozen=True, slots=True)
class ObservationGate:
    pair: PairGate
    observations: Observations
    source: str

    def __post_init__(self):
        if (type(self.pair) is not PairGate or type(self.observations) is not Observations
                or self.observations.scope != self.ledger.scope
                or _name(self.source) != self.observations.source):
            raise ValueError('incompatible observation stream')

    @property
    def ledger(self):
        return self.pair.ledger

    def _current(self):
        roots = frozenset(self.observations.roots)
        if (self.source in self.pair.sources or self.ledger.origins.get(self.source, roots) != roots
                or any(not roots.isdisjoint(self.ledger.origins[s]) for s in self.pair.sources)):
            return None
        return self.observations.latest(self.pair.incident)

    def accepts(self, texts):
        return self.pair.accepts(texts) and self._current() is not None

    def supports(self, event):
        return _event(event) and self._current() == event
