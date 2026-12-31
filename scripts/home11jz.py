"""Author-disjoint English home inquiries. Attribution and split in PT11JZ_PLAN."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

if __package__:
    from . import banking11js as banking
else:
    import banking11js as banking

jo = banking.jo
HOME = '5f6dbf6d38fc111217924945ac59c554e0b926d5aa836ecdd0d089d2ca48e1d9'
FILES = {**jo.FILES, **banking.FILES, 'home.csv': HOME}


def fingerprint(row):
    return sha256(row.astype('<i2').tobytes()).digest()


def valid_author(author):
    return type(author) is str and author.isascii() and author.isdecimal() and author[0] != '0'


def bucket(author):
    if not valid_author(author):
        raise ValueError('invalid author id')
    return int.from_bytes(sha256(('jz/'+author).encode()).digest()[:8], 'big') % 10


def schools(folder):
    raw = (Path(folder)/'home.csv').read_bytes()
    if sha256(raw).hexdigest() != HOME:
        raise ValueError('different home corpus')
    bank, other = banking.corpus(folder)
    seen = {fingerprint(x) for split in (bank, other) for block in split for x in block}
    for split in jo.source(folder, 'data_full.json').values():
        for text, _ in split:
            words = jo.tokens(text)
            if words:
                seen.add(fingerprint(jo.encode(words)))
    jo.source(folder, 'domains.json')
    old = len(seen)
    data = defaultdict(lambda: [[] for _ in range(10)])
    authors = [set() for _ in range(10)]
    count, current = Counter(), set()
    for entry in csv.DictReader(StringIO(raw.decode('utf-8'), newline=''), delimiter=';'):
        author = entry['userid']
        if (not valid_author(author) or not entry['answer']
                or entry['answer'].strip().lower() == 'null' or entry['status'].startswith('IRR')):
            count['ignored'] += 1
            continue
        words = jo.tokens(entry['answer'])
        if not words:
            count['empty'] += 1
            continue
        row = jo.encode(words)
        key = fingerprint(row)
        if key in seen or key in current:
            count['past' if key in seen else 'repeat'] += 1
            continue
        current.add(key)
        group = bucket(author)
        authors[group].add(author)
        data[(entry['scenario'], entry['intent'])][group].append(row)
    result = []
    for name in sorted(data):
        groups = data[name]
        train = [row for group in groups[:6] for row in group]
        if len(train) >= 32 and min(map(len, groups[6:])) >= 10:
            result.append(tuple(np.stack(block) for block in (train, *groups[6:])))
    sizes = [len(g) for g in authors]
    if (len(result) != 40 or len(set.union(*authors)) != sum(sizes)
            or old != 36373 or len(current) != 19738):
        raise ValueError('unexpected home classes, feature space or author overlap')
    record = dict(files=FILES, previous=old, excluded=dict(count), usable=len(current),
                  classes=len(data), authors=sizes, count=len(result),
                  panels=[[sum(len(b) for b in group), jo.stamp(np.vstack(group))]
                          for group in zip(*result, strict=True)])
    return result, np.stack([block[:20] for block in bank[:20]]), record


def lesson(groups, seed, prefix='jy'):
    # Both senders and recipient sample disjoint positions in the joint initial pool.
    ids = [Random(f'{prefix}-{seed}-{i}').sample(range(len(row[0])), 32)
           for i, row in enumerate(groups)]
    train = np.stack([part[0][choice] for part, choice in zip(groups, ids, strict=True)])
    extra = np.stack([part[1][:6] for part in groups])
    return train, extra, jo.digest(jo.wire(ids))


def questions(groups, panel):
    if type(panel) is not int or panel not in (7, 8, 9):
        raise ValueError('unknown evaluation panel')
    return np.stack([part[panel-5][:10] for part in groups])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: home11jz.py INPUT_DIRECTORY')
    print(jo.wire(schools(sys.argv[1])[2]).decode())
