"""JV inference. This file plus portable11jo.py and NumPy suffice."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys
import zlib

import numpy as np

JO = runpy.run_path(str(Path(__file__).with_name('portable11jo.py')))
FEATURES = 'jo-ascii-word4-trigram1-crc32-2048-l2-1024-v1'
LABELS = 'jv-classes-v1'
DIM = 2048


def digest(blob):
    return sha256(blob).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def seal(kind, data):
    inner = dict(format=kind, features=FEATURES, data=data)
    return wire(dict(inner, sha256=digest(wire(inner))))+b'\n'


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError('doppelter JSON-Schlüssel')
    return result


def unseal(blob, kind):
    record = json.loads(blob.decode('ascii'), object_pairs_hook=unique)
    if type(record) is not dict or 'data' not in record or seal(kind, record['data']) != blob:
        raise ValueError('Format oder Prüfsumme falsch')
    return record['data']


def label(value):
    if (type(value) is not str or not value or value != value.strip()
            or not value.isprintable()):
        raise ValueError('ungültige Klassenbezeichnung')
    return value


def classes(names):
    if type(names) is not list or len(names) < 2 or sorted(set(map(label, names))) != names:
        raise ValueError('ungültige Klassenliste')
    return names


def encode(text):
    """The frozen JO feature contract. No imports from the training suite."""
    if type(text) is not str:
        raise ValueError('Text erwartet')
    text.encode('utf-8')
    v = np.zeros(DIM, dtype=np.int64)
    for word in re.findall('[a-z0-9]+', text.lower()):
        v[zlib.crc32(('w:'+word).encode('ascii')) % DIM] += 4
        padded = '^'+word+'$'
        for i in range(len(word)):
            v[zlib.crc32(('c:'+padded[i:i+3]).encode('ascii')) % DIM] += 1
    if not v.any():
        raise ValueError('keine JO-Merkmale')
    return np.rint(1024*v/np.linalg.norm(v)).astype(np.int64)


def read(path, *, training):
    records = []
    fields = {'text', 'label'} if training else {'text'}
    with Path(path).open('rb') as f:
        for i, line in enumerate(f, 1):
            try:
                row = json.loads(line.decode('utf-8'), object_pairs_hook=unique)
                if type(row) is not dict or set(row) != fields:
                    raise ValueError('falsche Felder')
                records.append((encode(row['text']), label(row['label']) if training else None))
            except (ValueError, RecursionError):
                raise ValueError(f'ungültige Eingabe in Zeile {i}') from None
    if not records:
        raise ValueError('leere Eingabe')
    return records


def manifest(weights, names):
    return seal(LABELS, dict(head=digest(weights), names=classes(names)))


def load(folder):
    root = Path(folder)
    data = unseal((root/'labels.json').read_bytes(), LABELS)
    if type(data) is not dict or set(data) != {'head', 'names'}:
        raise ValueError('ungültige Klassentabelle')
    names = classes(data['names'])
    w = JO['unpack']((root/'head.jo').read_bytes(), data['head'])
    if w.shape != (len(names), DIM):
        raise ValueError('falsche Dimensionen')
    return w, names


def predict(folder, path):
    w, names = load(folder)
    requests = np.stack([x for x, _ in read(path, training=False)])
    decisions, _ = JO['predict'](requests, w)
    return b''.join(wire(dict(label=names[i]))+b'\n' for i in decisions)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Aufruf mit Einsatzordner und Fragen-JSONL')
    try:
        result = predict(*sys.argv[1:])
        if any(m.startswith('vibeweights') for m in sys.modules):
            raise RuntimeError('unerwarteter Projektimport')
        sys.stdout.buffer.write(result)
    except (ValueError, ArithmeticError, OSError, RecursionError):
        raise SystemExit('Ungültiger Einsatzordner oder ungültige Anfragen.') from None
