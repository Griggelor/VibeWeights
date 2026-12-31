"""Reconstruct KK directly from the nine pinned sources. No learner imports."""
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


JZ = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'utility11jy' / 'verify_jz.py'))
FILES = {
    **JZ['FILES'],
    'goemotions_1.csv': 'cac049036bad5d68d1081f72b65f2cc51e4df82af05e3e22cfa747051cac1af3',
    'goemotions_2.csv': 'f699ecc5aa425c1720c1d02475f1e41815244b680bd75b282eb770d2c76cd84d',
    'goemotions_3.csv': '467f1e7191af00f2e76cc7f425885c2dc304bea8aff284b10e8c460d22f2e1af',
}
LABELS = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 15, 17, 18, 20, 25, 26]
ABSENT = {'', '[deleted]', '[removed]', 'none', 'null', 'nan', 'deleted', 'automoderator'}


class PrefixIndex:
    """Index both prefixes under the same corpus-independent token ordering."""

    def __init__(self):
        self.by_word = defaultdict(set)

    @staticmethod
    def prefix(words):
        # If Jaccard >= 4/5, each side misses at most floor(size/5)
        # tokens. The first common token is therefore in *both* prefixes.
        # Longer words first to reduce postings for frequent short tokens.
        return sorted(words, key=lambda w: (-len(w), w))[:len(words)//5 + 1]

    def add(self, words):
        terms = frozenset(words)
        if not terms:
            raise ValueError('empty KK term set')
        for token in self.prefix(terms):
            self.by_word[token].add(terms)

    def near(self, words):
        terms = frozenset(words)
        if not terms:
            raise ValueError('empty KK term set')
        for token in self.prefix(terms):
            for other in self.by_word.get(token, ()):
                if 4 * len(other) <= 5 * len(terms) and 4 * len(terms) <= 5 * len(other):
                    if 5 * len(terms & other) >= 4 * len(terms | other):
                        return True
        return False


def inputs(folder):
    raw = {}
    for name, digest in FILES.items():
        data = (Path(folder) / name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f'KK source digest mismatch for {name}')
        raw[name] = data
    return raw


def table(raw, name, sep=','):
    rows = csv.reader(StringIO(raw[name].decode('utf-8-sig'), newline=''), delimiter=sep)
    header = next(rows)
    if len(set(header)) != len(header):
        raise ValueError('ambiguous KK columns')
    return header, rows


def history(raw):
    for entries in json.loads(raw['data_full.json']).values():
        for text, _ in entries:
            yield text
    for name, field, sep in [('home.csv', 'answer', ';'), ('train.csv', 'text', ','),
                             ('test.csv', 'text', ',')]:
        header, rows = table(raw, name, sep)
        idx = header.index(field)
        for row in rows:
            if row:
                yield row[idx]  # Include every status, including historical IRR entries.


def ballots(raw):
    expected = None
    content, raters = {}, set()
    counts = defaultdict(Counter)
    for part in (1, 2, 3):
        header, rows = table(raw, f'goemotions_{part}.csv')
        if len(header) != 37 or (expected is not None and header[9:] != expected):
            raise ValueError('inconsistent KK label order')
        expected = header[9:]
        slots = [header.index(k) for k in ('id', 'rater_id', 'author', 'link_id', 'text')]
        for row in rows:
            if not row:
                continue
            if len(row) != 37 or set(row[9:]) - {'0', '1'}:
                raise ValueError('invalid KK annotation')
            key, rater, author, link, text = (row[i] for i in slots)
            who, thread = author.strip().casefold(), link.strip()
            if who in ABSENT or not thread:
                continue
            if not key or not rater or (key, rater) in raters:
                raise ValueError('duplicate or absent KK annotation identity')
            raters.add((key, rater))
            entry = (who, thread, text)
            if key in content and content[key] != entry:
                raise ValueError('inconsistent KK comment')
            content[key] = entry
            counts[key].update(i for i, bit in enumerate(row[9:]) if bit == '1')
    ordered = []
    for key, tally in counts.items():
        agreed = [label for label, n in tally.items() if n > 1]
        if len(agreed) == 1 and agreed[0] in LABELS:
            ordered.append((sha256(b'kk/' + key.encode('utf-8')).hexdigest(), key,
                            LABELS.index(agreed[0]), content[key]))
    for _, _, slot, fields in sorted(ordered):
        yield slot, *fields


def build(folder):
    raw = inputs(folder)
    index, vectors = PrefixIndex(), set()
    encode, sparse = JZ['JO']['encode'], JZ['sparse']
    for text in history(raw):
        words = re.findall('[a-z0-9]+', text.lower())
        if words:
            index.add(words)
            vectors.add(sparse(encode(words)))
    previous = len(vectors)

    used = [0] * len(LABELS)
    train = np.empty((8, 16, 36, 2048), dtype='<i2')
    exam = np.empty((8, 16, 10, 2048), dtype='<i2')
    sources, links, excluded = set(), set(), Counter()
    for slot, person, link, text in ballots(raw):
        if used[slot] >= 368:
            excluded['full'] += 1
        elif person in sources or link in links:
            excluded['source'] += 1
        elif not (words := re.findall('[a-z0-9]+', text.lower())):
            excluded['empty'] += 1
        else:
            row = encode(words)
            key = sparse(row)
            if key in vectors:
                excluded['exact'] += 1
            elif index.near(words):
                excluded['similar'] += 1
            else:
                school, pos = divmod(used[slot], 46)
                if pos < 36:
                    train[school, slot, pos] = row
                else:
                    exam[school, slot, pos - 36] = row
                used[slot] += 1
                sources.add(person)
                links.add(link)
                index.add(words)
                vectors.add(key)
    if (used != [368] * 16 or len(sources) != 5888 or len(links) != 5888
            or len(vectors) != previous + 5888):
        raise ValueError('KK incomplete or overlapping schools')
    expected = dict(schema='vw-pools-1', published=0, files=FILES, labels=LABELS,
                    previous=previous, excluded=dict(excluded), authors=5888, threads=5888,
                    train=sha256(train.tobytes()).hexdigest(), exam=sha256(exam.tobytes()).hexdigest())
    return expected, train, exam


def verify(record, folder, pools):
    expected, train, exam = build(folder)
    if Path(record).read_bytes() != JZ['wire'](expected) + b'\n':
        raise ValueError('KK source, split or metadata mismatch')
    with np.load(Path(pools) / 'pools.npz', allow_pickle=False) as archive:
        if sorted(archive.files) != ['exam', 'train']:
            raise ValueError('unexpected KK archive members')
        for name, target in [('train', train), ('exam', exam)]:
            actual = archive[name]
            if actual.dtype != target.dtype or not np.array_equal(actual, target):
                raise ValueError(f'KK {name} tensor mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: verify_kk.py RECORD RAW_DIRECTORY POOLSDIR')
    verify(*sys.argv[1:])
    print('PT11KK OK: 9 pinned sources, 5888 disjoint entries, 8 schools, both complete tensors')
