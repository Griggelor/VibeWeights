"""Local immutable JV revisions and detached, label-free donor packages."""
from base64 import b64decode, b64encode
from pathlib import Path
import os
from tempfile import NamedTemporaryFile

import numpy as np

from . import assignment11js as js
from . import deploy11jv as io
from . import intent11jo as jo

STATE = 'jv-receiver-v1'
SOURCE = 'jv-source-v1'


def fresh(path, data):
    """Publish only complete files. Link creation cannot replace an existing name."""
    target = Path(path)
    with NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temporary = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            os.link(temporary, target)
        finally:
            f.close()
            temporary.unlink(missing_ok=True)


def checked(rows):
    if (type(rows) is not np.ndarray or rows.ndim != 2 or rows.dtype.kind != 'i'
            or len(rows) < 2 or rows.shape[1] != io.DIM
            or int(rows.min()) < -32768 or int(rows.max()) > 32768):
        raise ValueError('ungültige Regressionszeilen')
    # Componentwise rounding after unit normalization moves the norm by at
    # most sqrt(2048)/2. Zero directions carry no assignable information.
    if np.any(np.abs(np.linalg.norm(rows, axis=1)-32768) > np.sqrt(io.DIM)/2):
        raise ValueError('falsche Zeilennorm')
    return rows


def payload(rows, *, anonymous):
    rows = checked(rows)
    if anonymous:
        # Sort by exact portable bytes, preserving multiplicity.
        keys = [row.astype('<i4').tobytes() for row in rows]
        rows = rows[sorted(range(len(rows)), key=keys.__getitem__)]
    return b64encode(io.JO['pack'](rows)).decode('ascii')


def unpack(value):
    if type(value) is not str:
        raise ValueError('fehlende Gewichte')
    raw = b64decode(value, validate=True)
    if b64encode(raw).decode('ascii') != value:
        raise ValueError('nicht kanonische Gewichte')
    return checked(io.JO['unpack'](raw, io.digest(raw)))


def source(rows):
    return io.seal(SOURCE, payload(rows, anonymous=True))


def identity(rows):
    return io.digest(source(rows))


def train(path):
    examples = io.read(path, training=True)
    buckets, seen = {}, set()
    for x, y in examples:
        key = x.tobytes()
        if key in seen:
            raise ValueError('mehrfacher Merkmalsvektor im Unterricht')
        seen.add(key)
        buckets.setdefault(y, []).append(x)
    names = io.classes(sorted(buckets))
    groups = [sorted(buckets[k], key=lambda x: x.astype('<i2').tobytes()) for k in names]
    # The rows stay grouped only for deterministic summation. All observations
    # enter the regression exactly once, including the larger classes.
    x = np.concatenate(groups).astype(float)
    y = np.repeat(np.eye(len(names)), [len(g) for g in groups], axis=0)
    penalty = np.sum(x*x)/len(x)
    if len(x) < x.shape[1]:
        weights = x.T @ np.linalg.solve(x@x.T+penalty*np.eye(len(x)), y)
    else:
        weights = np.linalg.solve(x.T@x+penalty*np.eye(x.shape[1]), x.T@y)
    rows = np.rint(weights.T*10**9).astype(np.int64)
    return names, checked(jo.unit(rows))


class Receiver:
    """Every operation starts from a file and returns a new candidate revision."""
    def __init__(self, names, own, sources):
        if len(io.classes(names)) != len(checked(own)):
            raise ValueError('lokale Klassenzahl falsch')
        if type(sources) is not dict:
            raise ValueError('ungültige Quellenliste')
        local_id = identity(own)
        for key, bank in sources.items():
            if checked(bank).shape != own.shape or key != identity(bank) or key == local_id:
                raise ValueError('fremde Dimension, falsche Kennung oder Eigenkopie')
        self.names, self.own = names, own
        self.sources = dict(sorted(sources.items()))

    @classmethod
    def load(cls, path):
        data = io.unseal(Path(path).read_bytes(), STATE)
        if (type(data) is not dict or set(data) != {'names', 'own', 'sources'}
                or type(data['sources']) is not dict):
            raise ValueError('ungültige Revision')
        obj = cls(data['names'], unpack(data['own']), {k: unpack(v) for k, v in data['sources'].items()})
        if obj.data() != data:
            raise ValueError('nicht kanonische Revision')
        return obj

    def data(self):
        return dict(names=self.names, own=payload(self.own, anonymous=False),
                    sources={k: payload(rows, anonymous=True) for k, rows in self.sources.items()})

    def save(self, path):
        fresh(path, io.seal(STATE, self.data()))

    def add(self, path, *, same_classes):
        if same_classes is not True:
            raise ValueError('gemeinsamer Klassensatz nicht bestätigt')
        rows = unpack(io.unseal(Path(path).read_bytes(), SOURCE))
        canonical = unpack(payload(rows, anonymous=True))
        key = identity(canonical)
        if key in self.sources:
            raise ValueError('Quelle bereits vorhanden')
        return Receiver(self.names, self.own, self.sources | {key: canonical})

    def remove(self, key):
        if key not in self.sources:
            raise ValueError('unbekannte Quelle')
        return Receiver(self.names, self.own, {k: v for k, v in self.sources.items() if k != key})

    def retrain(self, path):
        names, own = train(path)
        if names != self.names:
            raise ValueError('lokale Klassen geändert')
        return Receiver(names, own, self.sources)

    def combine(self):
        banks = list(self.sources.values())
        links = [js.optimal(self.own, rows) for rows in banks]
        return js.apply(self.own, banks, links)

    def compile(self, folder):
        packet = io.JO['pack'](self.combine())
        table = io.manifest(packet, self.names)
        root = Path(folder)
        root.mkdir(mode=0o700)
        # A partial directory without the matching table cannot be deployed.
        fresh(root/'head.jo', packet)
        fresh(root/'labels.json', table)
        io.load(root)
