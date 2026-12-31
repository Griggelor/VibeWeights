"""Partial transfer of JV packages with different class counts, offline lab only."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from . import deploy11jv as io
from . import transfer11jv as jv
from .intent11jo import unit
from .partial11ju import threshold

FORMAT = 'kf-unequal-v1'


def mutual(left, right, cutoff):
    """Rectangular, positive, strict in both directions. Ties leave a hole."""
    if type(cutoff) is not int or cutoff < 0:
        raise ValueError('ungültige Grenze')
    # JV bounds both operands to 2048 signed terms of magnitude <= 32768.
    scores = (jv.checked(left).astype(float) @ jv.checked(right).astype(float).T).astype(np.int64)
    row = scores == scores.max(axis=1, keepdims=True)
    col = scores == scores.max(axis=0, keepdims=True)
    valid = (row & col & (scores > cutoff) & (row.sum(axis=1, keepdims=True) == 1)
             & (col.sum(axis=0) == 1))
    return np.where(valid.any(axis=1), valid.argmax(axis=1), -1)


def parameters(names, own, halves, eligible, calibration):
    shape = jv.checked(own).shape
    if (len(io.classes(names)) != len(own) or type(halves) is not tuple or len(halves) != 2
            or any(jv.checked(group).shape != shape for group in halves)
            or type(eligible) is not list or len(eligible) != len(own)
            or any(type(x) is not bool for x in eligible)):
        raise ValueError('inkonsistenter Eigenunterricht')
    mask = np.array(eligible)
    if not np.array_equal(halves[0][~mask], halves[1][~mask]):
        raise ValueError('widersprüchliche Einzelbeobachtung')
    if calibration is not None:
        if (type(calibration) is not tuple or len(calibration) != 2
                or any(len(jv.checked(group)) != sum(eligible) for group in calibration)):
            raise ValueError('inkonsistente Kalibrierung')
        return max(0, threshold(*calibration))
    if sum(eligible) < 2:
        return None
    return max(0, threshold(*(group[mask] for group in halves)))


def row_key(row):
    return row.astype('<i4').tobytes()


class Receiver:
    """Only current sources and summarized local directions persist."""
    def __init__(self, names, own, halves, eligible, sources, calibration=None):
        self.cutoff = parameters(names, own, halves, eligible, calibration)
        self.calibration = calibration
        if type(sources) is not dict:
            raise ValueError('ungültige Quellenliste')
        local_key = jv.identity(own)
        self.sources = {}
        for key, rows in sorted(sources.items()):
            if key == local_key or key != jv.identity(rows):
                raise ValueError('Eigenkopie oder falsche Kennung')
            self.sources[key] = jv.unpack(jv.payload(rows, anonymous=True))
        self.names, self.own = names, own
        self.halves, self.eligible = halves, eligible

    @classmethod
    def train(cls, path, *, regression=False):
        if type(regression) is not bool:
            raise ValueError('ungültige Laborvariante')
        # All views must come from exactly the same bytes, even if the input changes.
        with TemporaryDirectory() as work:
            snapshot = Path(work)/'train.jsonl'
            snapshot.write_bytes(Path(path).read_bytes())
            names, own = jv.train(snapshot)
            buckets = {k: [] for k in names}
            with snapshot.open('rb') as lines:
                for (vector, name), line in zip(io.read(snapshot, training=True), lines, strict=True):
                    buckets[name].append((vector, line.rstrip(b'\r\n')+b'\n'))
            for group in buckets.values():
                group.sort(key=lambda pair: pair[0].astype('<i2').tobytes())
            eligible = [len(g) >= 2 for g in buckets.values()]
            halves, fits = [], []
            for side in range(2):
                # Singletons compete on both sides but cannot receive a proposal.
                selected = [group[side::2] or group for group in buckets.values()]
                vectors = [np.sum([x for x, _ in g], axis=0) for g in selected]
                halves.append(unit(np.stack(vectors)))
                if regression and sum(eligible) >= 2:
                    fold = Path(work)/f'{side}.jsonl'
                    fold.write_bytes(b''.join(raw for g, ok in zip(selected, eligible, strict=True)
                                              if ok for _, raw in g))
                    fits.append(jv.train(fold)[1])
        return cls(names, own, tuple(halves), eligible, {}, tuple(fits) if fits else None)

    def data(self):
        record = dict(names=self.names, own=jv.payload(self.own, anonymous=False),
                      halves=[jv.payload(h, anonymous=False) for h in self.halves],
                      eligible=self.eligible,
                      sources={k:jv.payload(v, anonymous=True) for k, v in self.sources.items()})
        if self.calibration is not None:
            record['calibration'] = [jv.payload(h, anonymous=False) for h in self.calibration]
        return record

    @classmethod
    def load(cls, path):
        data = io.unseal(Path(path).read_bytes(), FORMAT)
        required = {'names', 'own', 'halves', 'eligible', 'sources'}
        if (type(data) is not dict or set(data) not in (required, required | {'calibration'})
                or type(data.get('calibration', [])) is not list
                or type(data['halves']) is not list or type(data['sources']) is not dict):
            raise ValueError('ungültige KF-Revision')
        state = cls(data['names'], jv.unpack(data['own']), tuple(map(jv.unpack, data['halves'])),
                    data['eligible'], {k:jv.unpack(v) for k, v in data['sources'].items()},
                    tuple(map(jv.unpack, data['calibration'])) if 'calibration' in data else None)
        if state.data() != data:
            raise ValueError('nicht kanonische KF-Revision')
        return state

    def save(self, path):
        jv.fresh(path, io.seal(FORMAT, self.data()))

    def _replace(self, sources):
        return Receiver(self.names, self.own, self.halves, self.eligible, sources, self.calibration)

    def add(self, path, *, lab_partial):
        if lab_partial is not True:
            raise ValueError('Laborwahl erforderlich')
        rows = jv.unpack(io.unseal(Path(path).read_bytes(), jv.SOURCE))
        key = jv.identity(rows)
        if key in self.sources:
            raise ValueError('Quelle bereits vorhanden')
        return self._replace(self.sources | {key: rows})

    def drop(self, key):
        if key not in self.sources:
            raise ValueError('unbekannte Quelle')
        return self._replace({k:v for k, v in self.sources.items() if k != key})

    def project(self, *, control=False):
        """Return effective rows and their exact origin. The control is research only."""
        if type(control) is not bool:
            raise ValueError('ungültiger Vergleich')
        used = {row_key(row) for row in self.own}
        total = self.own.astype(np.int64)
        active = np.zeros(len(total), dtype=bool)
        assignments = {}
        copies = products = 0
        for key, rows in self.sources.items():
            size = len(rows)*len(total)
            if control:
                slots = mutual(self.own, rows, 0)
                products += size
            elif self.cutoff is None:
                slots = np.full(len(total), -1, dtype=np.int64)
            else:
                slots = mutual(self.own, rows, self.cutoff)
                slots[~np.asarray(self.eligible)] = -1
                comparison = 0 if self.calibration is not None else self.cutoff
                for part in self.halves:
                    slots[slots != mutual(part, rows, comparison)] = -1
                products += 3*size
            for i in np.flatnonzero(slots >= 0):
                row = rows[slots[i]]
                fingerprint = row_key(row)
                if fingerprint in used:
                    slots[i] = -1
                    copies += 1
                    continue
                used.add(fingerprint)
                total[i] += row
                active[i] = True
            assignments[key] = slots.tolist()
        if active.any():
            total[active] = unit(total[active])
        return total, dict(links=assignments, copies=copies, products=products,
                           cutoff=0 if control else self.cutoff)

    def compile(self, folder, *, lab_partial):
        if lab_partial is not True:
            raise ValueError('Laborwahl erforderlich')
        weights, record = self.project()
        jv.Receiver(self.names, weights, {}).compile(folder)
        return record
