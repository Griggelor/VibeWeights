"""Offline, source-scoped corrections for the reciprocal PT11BN bridge."""
from copy import copy
from hashlib import sha256
import json
from threading import Lock

if __package__:
    from .bridge11bn import Bridge, canonical, unique
else:
    from bridge11bn import Bridge, canonical, unique


def _source(value):
    # Opaque identifiers. Never normalize or merge two different reporters.
    if type(value) is not str or not 1 <= len(value) <= 128 or not value.strip():
        raise ValueError('invalid source ID')
    value.encode('utf-8')  # reject unpaired surrogates


def _state(reports, quorum):
    if not reports:
        return 'empty'
    if len(set(reports.values())) > 1:
        return 'conflict'
    return 'active' if len(reports) >= quorum else 'pending'


class SourceBook:
    """One current report per (English key, source). Last withdrawal clears quorum.

    The public revision counts all accepted writes, including pending reports.
    Only effective lessons enter the private bridge. None is a real lesson.
    """

    def __init__(self, graph):
        try:
            bridge = Bridge(graph)
        except (TypeError, OverflowError, RecursionError) as exc:
            raise ValueError('invalid graph') from exc
        self._init(bridge)

    def _init(self, bridge):
        self._bridge = bridge
        self._entries = {}
        self._revision = 0
        self._lock = Lock()

    def fresh(self):
        """Start an independent, empty trial sharing only the static BN graph."""
        with self._lock:
            bridge = copy(self._bridge)
            bridge._lessons = {}
            bridge.revision = 0
        obj = type(self).__new__(type(self))
        obj._init(bridge)
        return obj

    @property
    def identity(self):
        return self._bridge.identity

    @property
    def revision(self):
        with self._lock:
            return self._revision

    def _check(self, key, target=None):
        if target is not None and type(target) is not str:
            raise ValueError('invalid target')
        self._bridge._check(key, target)

    def status(self, key):
        with self._lock:
            self._check(key)
            quorum, reports = self._entries.get(key, (None, {}))
            return dict(state=_state(reports, quorum), sources=sorted(reports), quorum=quorum)

    def read(self, key):
        if type(key) is not str:
            raise ValueError('invalid key')
        with self._lock:
            result = self._bridge.read(key)
            origin = result['source']
            result['sources'] = sorted(self._entries[origin][1]) if origin else []
            return result

    def teach(self, key, source, target, revision, *, quorum=1):
        if type(quorum) is not int or quorum not in (1, 2):
            raise ValueError('invalid quorum')
        self._write(key, source, target, revision, quorum)

    def forget(self, key, source, revision):
        self._write(key, source, None, revision, None)

    def _write(self, key, source, target, revision, quorum):
        with self._lock:
            if type(revision) is not int or revision != self._revision:
                raise ValueError('stale or invalid revision')
            self._check(key, target)
            _source(source)
            required, current = self._entries.get(key, (quorum, {}))
            reports = current.copy()
            if quorum is None:
                if source not in reports:
                    raise ValueError('missing report')
                del reports[source]
            elif required != quorum:
                raise ValueError('quorum is fixed per key')
            else:
                reports[source] = target
            self._replace(key, required, reports)
            self._revision += 1

    def _replace(self, key, quorum, reports):
        bridge = self._bridge
        if _state(reports, quorum) == 'active':
            bridge.revise(key, next(iter(reports.values())), bridge.revision)
        elif key in bridge._lessons:
            bridge.revise(key, None, bridge.revision, forget=True)
        if reports:
            self._entries[key] = (quorum, reports)
        else:
            del self._entries[key]

    def snapshot(self):
        with self._lock:
            state = dict(graph=self._bridge.identity, revision=self._revision, entries=self._entries)
            return canonical(dict(state=state, checksum=sha256(canonical(state)).hexdigest()))

    @classmethod
    def restore(cls, graph, data):
        """Validate canonical BN-style bytes, then derive all effective lessons anew."""
        if type(data) is not bytes:
            raise ValueError('expected snapshot bytes')
        try:
            raw = json.loads(data.decode('utf-8'), object_pairs_hook=unique)
            state = raw['state']
            if (type(state) is not dict or set(state) != {'graph', 'revision', 'entries'}
                    or type(state['revision']) is not int or type(state['entries']) is not dict
                    or raw['checksum'] != sha256(canonical(state)).hexdigest()
                    or set(raw) != {'state', 'checksum'} or canonical(raw) != data):
                raise ValueError('invalid snapshot')
        except (KeyError, TypeError, RecursionError) as exc:
            raise ValueError('invalid snapshot') from exc
        obj = cls(graph)
        if state['graph'] != obj._bridge.identity:
            raise ValueError('graph mismatch')
        minimum = 0
        for key, entry in state['entries'].items():
            obj._check(key)
            if (type(entry) is not list or len(entry) != 2 or type(entry[0]) is not int
                    or entry[0] not in (1, 2) or type(entry[1]) is not dict or not entry[1]):
                raise ValueError('invalid entry')
            quorum, reports = entry
            for source, target in reports.items():
                _source(source)
                obj._check(key, target)
            minimum += len(reports)
            obj._replace(key, quorum, reports)
        if state['revision'] < minimum or (not obj._entries and state['revision'] == 1):
            raise ValueError('impossible revision')
        obj._revision = state['revision']
        return obj
