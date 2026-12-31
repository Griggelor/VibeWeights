"""Reconstruct the JZ split from all six original files, without learner imports."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
JS = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_js.py'))
JO = JS['jo']
HOME = '5f6dbf6d38fc111217924945ac59c554e0b926d5aa836ecdd0d089d2ca48e1d9'
FILES = dict(JS['FILES'], **{'data_full.json': JO['RAW'], 'domains.json': JO['DOMAINS'],
                             'home.csv': HOME})


def wire(record):
    return json.dumps(record, sort_keys=True, separators=(',', ':')).encode('ascii')


def sparse(row):
    """Exact nonzero positions and values, in place of a vector digest."""
    positions = np.flatnonzero(row)
    return positions.astype('<u2').tobytes() + row[positions].astype('<u2').tobytes()


def build(folder):
    raw = (Path(folder)/'home.csv').read_bytes()
    if sha256(raw).hexdigest() != HOME:
        raise ValueError('JZ home input changed')
    forbidden = set()
    clinc, _ = JO['load'](folder)
    for examples in clinc.values():
        for text, _ in examples:
            tokens = re.findall('[a-z0-9]+', text.lower())
            if tokens:
                forbidden.add(sparse(JO['encode'](tokens)))
    train, test = JS['corpus'](folder)
    for block in train + test:
        forbidden.update(map(sparse, block))
    far = np.array([block[:20] for block in train[:20]])
    del train, test, clinc
    authors = {}
    seen = set()
    records = defaultdict(list)
    excluded = Counter()
    source = csv.reader(StringIO(raw.decode(), newline=''), delimiter=';')
    header = next(source)
    slots = [header.index(key) for key in ['userid', 'answer', 'status', 'scenario', 'intent']]
    for entry in source:
        userid, text, status, domain, intent = [entry[i] for i in slots]
        if (not re.fullmatch('[1-9][0-9]*', userid)
                or not text or text.strip().lower() == 'null' or status[:3] == 'IRR'):
            excluded['ignored'] += 1
            continue
        terms = re.findall('[a-z0-9]+', text.lower())
        if not terms:
            excluded['empty'] += 1
            continue
        vector = JO['encode'](terms)
        key = sparse(vector)
        if key in forbidden or key in seen:
            excluded['past' if key in forbidden else 'repeat'] += 1
            continue
        seen.add(key)
        group = int(sha256(b'jz/'+userid.encode('utf-8')).hexdigest()[:16], 16) % 10
        if authors.setdefault(userid, group) != group:
            raise ValueError('JZ inconsistent author group')
        records[domain, intent].append((group, vector.astype(np.int16)))
    selected = []
    for label in sorted(records):
        by_group = [[v for owner, v in records[label] if owner == g] for g in range(10)]
        pools = [sum(by_group[:6], [])] + by_group[6:]
        if all(len(x) >= need for x, need in zip(pools, (32, 10, 10, 10, 10), strict=True)):
            selected.append(tuple(np.asarray(x) for x in pools))
    if len(selected) != 40 or len(forbidden) != 36373 or len(seen) != 19738:
        raise ValueError('JZ universe mismatch')
    panels = []
    for blocks in zip(*selected, strict=True):
        h = sha256()
        for block in blocks:
            h.update(block.astype('<i4').tobytes())
        panels.append([sum(map(len, blocks)), h.hexdigest()])
    sizes = Counter(authors.values())
    report = dict(files=FILES, previous=len(forbidden), excluded=dict(excluded),
                  usable=len(seen), classes=len(records), authors=[sizes[i] for i in range(10)],
                  count=len(selected), panels=panels)
    return selected, far, report


def verify(record, folder):
    groups, far, expected = build(folder)
    if Path(record).read_bytes() != wire(expected) + b'\n':
        raise ValueError('JZ data, author or split evidence mismatch')
    return groups, far


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_jz.py RECORD INPUT_DIRECTORY')
    verify(*sys.argv[1:])
    print('PT11JZ OK: 6 sources, 40 classes, 5 panels, 19738 distinct vectors')
