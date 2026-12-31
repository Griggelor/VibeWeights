"""Offline rectangular transfer with a union of active JV rows and held-out effects."""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from . import deploy11jv as io
from . import revision11kc as kc
from . import transfer11jv as jv
from . import unequal11kf as kf
from . import utility11jy as jy

FORMAT = 'kn-receiver-v1'


@dataclass(frozen=True)
class Local:
    names: list
    own: np.ndarray
    lessons: str
    folds: tuple

    @classmethod
    def train(cls, path):
        # One snapshot across all fits. No examples persist in the receiver or head.
        with TemporaryDirectory() as work:
            snapshot = Path(work)/'train'
            snapshot.write_bytes(Path(path).read_bytes())
            names, own = jv.train(snapshot)
            buckets = {k: [] for k in names}
            with snapshot.open('rb') as lines:
                for (x, k), raw in zip(io.read(snapshot, training=True), lines, strict=True):
                    buckets[k].append((x.astype('<i2').tobytes(), x, raw.rstrip(b'\r\n')+b'\n'))
            groups = [sorted(rows, key=lambda e: e[0]) for rows in buckets.values()]
            if min(map(len, groups)) < 2:
                raise ValueError('mindestens zwei Lektionen je Klasse für die Gegenprobe erforderlich')
            lessons = io.digest(io.wire([[io.digest(key) for key, _, _ in g] for g in groups]))
            folds = []
            for side in range(3):
                held = [(i, x) for i, g in enumerate(groups) for _, x, _ in g[side::3]]
                if not held:
                    continue
                snapshot.write_bytes(b''.join(raw for g in groups for j, (_, _, raw) in enumerate(g)
                                              if j % 3 != side))
                labels, sub = jv.train(snapshot)
                if labels != names:
                    raise ValueError('unvollständiger Teilunterricht')
                folds.append((sub, np.stack([x for _, x in held]), np.array([i for i, _ in held])))
        return cls(names, own, lessons, tuple(folds))

    def event(self):
        # Also bind the in-memory folds. Arrays nested in a frozen dataclass are mutable.
        folds = [[io.digest(part.astype('<i8').tobytes()) for part in fold] for fold in self.folds]
        order = io.digest(io.wire([FORMAT, self.lessons, jv.payload(self.own, anonymous=False), folds]))
        return [kc.LOCAL, 'new', 'put', jv.identity(self.own), order]


def pairs(own, rows):
    """Match after removing exact self-copies in this fit, including the one-row case."""
    local = set(map(kf.row_key, own))
    keys = sorted(rows.keys() - local)
    if not keys:
        return {}
    if len(keys) == 1:
        scores = own.astype(np.int64) @ rows[keys[0]].astype(np.int64)
        best = int(scores.argmax())
        return {best: keys[0]} if scores[best] > 0 and (scores == scores[best]).sum() == 1 else {}
    ids = kf.mutual(own, np.stack([rows[k] for k in keys]), 0)
    return {i: keys[j] for i, j in enumerate(ids) if j >= 0}


def estimate(local, sources):
    """JY single-row effects. Distinct slots never duplicate a row in the estimator."""
    rows, owners = {}, {}
    for name in sorted(sources):
        for row in jv.checked(sources[name]):
            key = kf.row_key(row)
            rows[key] = row
            owners.setdefault(key, set()).add(name)
    # A copy of the complete local model must not masquerade as an external
    # lesson when it differs from a fold model. Reject it before every match.
    excluded = set(rows).intersection(map(kf.row_key, local.own))
    available = {k: v for k, v in rows.items() if k not in excluded}
    history = []
    for own, exam, gold in local.folds:
        chosen = pairs(own, available)
        # Reindex each mutually unique pair into the corresponding square JY slot.
        bank = np.zeros_like(own)
        ids = np.full(len(own), -1, dtype=np.int64)
        for i, key in chosen.items():
            bank[i] = rows[key]
            ids[i] = i
        history.append((chosen, jy.effects(own, bank, ids, exam, gold)))
    proposals = []
    for i, key in pairs(local.own, rows).items():
        matched = [counts[i] for chosen, counts in history if chosen.get(i) == key]
        counts = sum(matched, np.zeros((len(jy.LEVELS), 2), dtype=np.int64))
        choice = int((counts[:, 0]-counts[:, 1]).argmax())
        proposals.append(dict(target=i, row=io.digest(key), owners=sorted(owners[key]), folds=len(matched),
                              effects=counts.tolist(), quarters=jy.LEVELS[choice]))
    return dict(distinct=len(rows), copies=sum(map(len, sources.values()))-len(rows),
                self_copies=len(excluded),
                proposals=proposals), {io.digest(key): row for key, row in rows.items()}


def project(local, sources):
    report, rows = estimate(local, sources)
    head = local.own.copy()
    for entry in report['proposals']:
        i, scale = entry['target'], entry['quarters']
        if scale:
            added = rows[entry['row']].astype(np.int64)
            head[i] = jy.ju.unit((4*local.own[i].astype(np.int64)+scale*added)[None])[0]
    return head, report


@dataclass(frozen=True)
class Revision:
    """Immutable KN archive. KC validates per-line transitions, JV validates packets."""
    blob: bytes

    def __post_init__(self):
        self._read()

    def _read(self):
        data = io.unseal(self.blob, FORMAT)
        if type(data) is not dict or set(data) != {'names', 'events', 'sources'}:
            raise ValueError('ungültiger KN-Stand')
        names = io.classes(data['names'])
        events, sources = data['events'], data['sources']
        status = kc.replay(names, events)
        if (type(sources) is not dict or any(e[0] == kc.LOCAL for e in events[1:])
                or set(sources) != {k for k, s in status.items() if k != kc.LOCAL and s['content']}):
            raise ValueError('falsche aktive Linien')
        banks = {}
        for name, value in sources.items():
            bank = jv.unpack(value)
            if (jv.identity(bank) != status[name]['content']
                    or jv.payload(bank, anonymous=True) != value):
                raise ValueError('inkonsistentes Geberpaket')
            banks[name] = bank
        return data, status, banks

    @classmethod
    def init(cls, local):
        return cls(io.seal(FORMAT, dict(names=local.names, events=[local.event()], sources={})))

    @classmethod
    def load(cls, path):
        return cls(Path(path).read_bytes())

    def save(self, path):
        jv.fresh(path, self.blob)

    def status(self):
        return self._read()[1]

    def _update(self, name, prior, op, bank):
        if kc.line_name(name) == kc.LOCAL:
            raise ValueError('fester Eigenunterricht')
        data, _, _ = self._read()
        key = None if bank is None else jv.identity(bank)
        data['events'].append([name, prior, op, key, None])
        kc.replay(data['names'], data['events'])
        if bank is None:
            del data['sources'][name]
        else:
            data['sources'][name] = jv.payload(bank, anonymous=True)
        return Revision(io.seal(FORMAT, data))

    def put(self, name, prior, package, *, lab_partial, restore=False):
        if lab_partial is not True or type(restore) is not bool:
            raise ValueError('explizite Laborwahl erforderlich')
        bank = jv.unpack(io.unseal(Path(package).read_bytes(), jv.SOURCE))
        return self._update(name, prior, 'restore' if restore else 'put', bank)

    def drop(self, name, prior):
        return self._update(name, prior, 'drop', None)

    def compile(self, local, folder, *, lab_partial):
        data, _, banks = self._read()
        if lab_partial is not True or local.names != data['names'] or local.event() != data['events'][0]:
            raise ValueError('abweichender Eigenunterricht oder fehlende Laborwahl')
        head, report = project(local, banks)
        jv.Receiver(local.names, head, {}).compile(folder)
        return report
