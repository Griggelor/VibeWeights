"""Immutable local history over JV. A line identifies a local slot, not a sender."""
import re
from pathlib import Path

from . import deploy11jv as io
from . import transfer11jv as jv

FORMAT = 'kc-receiver-v1'
LOCAL = 'local'


class CopyError(ValueError):
    """The same canonical JV content cannot be counted twice."""


def line_name(name):
    if type(name) is not str or re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]*', name) is None:
        raise ValueError('ungültige Linie')
    return name


def local_order(receiver):
    # A JV package intentionally hides order. A local restoration must also
    # reproduce each label's association with its row.
    return io.digest(io.wire([receiver.names, jv.payload(receiver.own, anonymous=False)]))


def replay(names, events):
    """Validate all transitions, retaining only fingerprints for retired payloads."""
    if type(events) is not list or not events:
        raise ValueError('fehlende Historie')
    status, owner = {}, {}
    for i, event in enumerate(events):
        if type(event) is not list or len(event) != 5:
            raise ValueError('ungültiger Übergang')
        name, prior, op, key, order = event
        line_name(name)
        if name == LOCAL:
            if type(order) is not str or not re.fullmatch('[0-9a-f]{64}', order):
                raise ValueError('fehlende Klassenzuordnung')
        elif order is not None:
            raise ValueError('unerwartete Klassenzuordnung')
        previous = status.get(name, dict(token='new', content=None))
        if (not i and name != LOCAL) or prior != previous['token']:
            raise ValueError('falscher Vorgänger')
        if op == 'drop':
            if name == LOCAL or previous['content'] is None or key is not None:
                raise ValueError('unzulässiger Entzug')
        else:
            if type(key) is not str or not re.fullmatch('[0-9a-f]{64}', key):
                raise ValueError('ungültige Inhaltskennung')
            if key == previous['content'] or owner.get(key, (name, order)) != (name, order):
                raise CopyError('identischer Inhalt')
            if op != ('restore' if key in owner else 'put'):
                raise ValueError('Wiederherstellung ausdrücklich angeben')
            owner[key] = (name, order)
        status[name] = dict(token=io.digest(io.wire([FORMAT, names, event])), content=key, order=order)
    return status


class Revision:
    """The sole serialized state is immutable. Recheck JV and history before use."""
    __slots__ = ('_blob',)

    def __init__(self, blob):
        self._blob = blob
        self._read()

    def _read(self):
        data = io.unseal(self._blob, FORMAT)
        if type(data) is not dict or set(data) != {'receiver', 'events'}:
            raise ValueError('ungültige Revision')
        raw, events = data['receiver'], data['events']
        if (type(raw) is not dict or set(raw) != {'names', 'own', 'sources'}
                or type(raw['sources']) is not dict):
            raise ValueError('ungültiger Empfänger')
        receiver = jv.Receiver(raw['names'], jv.unpack(raw['own']),
                               {k: jv.unpack(v) for k, v in raw['sources'].items()})
        status = replay(receiver.names, events)
        keys = {v['content'] for k, v in status.items() if k != LOCAL and v['content']}
        if (receiver.data() != raw or status[LOCAL]['content'] != jv.identity(receiver.own)
                or status[LOCAL]['order'] != local_order(receiver) or keys != set(receiver.sources)):
            raise ValueError('Historie und Gewichte widersprechen sich')
        return receiver, events, status

    @classmethod
    def load(cls, path):
        return cls(Path(path).read_bytes())

    @classmethod
    def init(cls, path):
        receiver = jv.Receiver.load(path)
        if receiver.sources:
            raise ValueError('reiner Eigenstand erforderlich')
        first = [LOCAL, 'new', 'put', jv.identity(receiver.own), local_order(receiver)]
        return cls(io.seal(FORMAT, dict(receiver=receiver.data(), events=[first])))

    def save(self, path):
        self._read()
        jv.fresh(path, self._blob)

    def receiver(self):
        return self._read()[0]

    def status(self):
        return self._read()[2]

    def _start(self, name, prior):
        receiver, events, status = self._read()
        entry = status.get(line_name(name), dict(token='new', content=None))
        if prior != entry['token']:
            raise ValueError('falscher Vorgänger')
        return receiver, events, entry['content']

    @classmethod
    def _finish(cls, receiver, events, name, prior, op, key):
        history = events + [[name, prior, op, key, local_order(receiver) if name == LOCAL else None]]
        return cls(io.seal(FORMAT, dict(receiver=receiver.data(), events=history)))

    def put(self, name, prior, path, *, same_classes, restore=False):
        if name == LOCAL or same_classes is not True or type(restore) is not bool:
            raise ValueError('Geberlinie und gemeinsamer Klassensatz erforderlich')
        receiver, events, old = self._start(name, prior)
        rows = jv.unpack(io.unseal(Path(path).read_bytes(), jv.SOURCE))
        key = jv.identity(rows)
        op = 'restore' if restore else 'put'
        replay(receiver.names, events + [[name, prior, op, key, None]])
        if old is not None:
            receiver = receiver.remove(old)
        canonical = jv.unpack(jv.payload(rows, anonymous=True))
        updated = jv.Receiver(receiver.names, receiver.own, receiver.sources | {key: canonical})
        return self._finish(updated, events, name, prior, op, key)

    def drop(self, name, prior):
        receiver, events, old = self._start(name, prior)
        if name == LOCAL or old is None:
            raise ValueError('Geber nicht aktiv')
        return self._finish(receiver.remove(old), events, name, prior, 'drop', None)

    def retrain(self, prior, path, *, restore=False):
        if type(restore) is not bool:
            raise ValueError('ungültiger Modus')
        receiver, events, _ = self._start(LOCAL, prior)
        updated = receiver.retrain(path)
        return self._finish(updated, events, LOCAL, prior, 'restore' if restore else 'put',
                            jv.identity(updated.own))
