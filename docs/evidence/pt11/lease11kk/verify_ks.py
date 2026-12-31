"""Reconstruct the original KK exclusions and the fresh KS panel from raw sources."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
KK = runpy.run_path(str(HERE/'verify_kk.py'))
KR = runpy.run_path(str(HERE/'verify_kr.py'))
wire = KR['wire']
encode, sparse = KK['JZ']['JO']['encode'], KK['JZ']['sparse']
KK_HASH = 'a7ef708b1babc078d0c78ac18e001a000adff5b3ebf86bf758a04edc107db433'
KR_HASH = '6ef9d460c61a514f7cd8a9d854d0bd83af233660ebe9459355047820726c423c'


class Registry:
    """Retain authors, threads, exact sparse vectors and lexical sets across passes."""

    def __init__(self, history):
        self.authors, self.threads, self.vectors = set(), set(), set()
        self.words = KK['PrefixIndex']()
        for text in history:
            terms = re.findall('[a-z0-9]+', text.lower())
            if terms:
                self.words.add(terms)
                self.vectors.add(sparse(encode(terms)))

    def select(self, comments, quotas):
        rows = {slot: [] for slot in quotas}
        rejected = Counter()
        before = (len(self.authors), len(self.threads), len(self.vectors))
        for slot, person, thread, text in comments:
            if slot not in rows:
                continue
            if len(rows[slot]) == quotas[slot]:
                rejected['full'] += 1
                continue
            if person in self.authors or thread in self.threads:
                rejected['source'] += 1
                continue
            terms = re.findall('[a-z0-9]+', text.lower())
            if not terms:
                rejected['empty'] += 1
                continue
            image = encode(terms)
            key = sparse(image)
            if key in self.vectors:
                rejected['exact'] += 1
            elif self.words.near(terms):
                rejected['similar'] += 1
            else:
                self.authors.add(person)
                self.threads.add(thread)
                self.vectors.add(key)
                self.words.add(terms)
                rows[slot].append(image.astype('<i2'))
        after = (len(self.authors), len(self.threads), len(self.vectors))
        if (any(len(group) != quotas[k] for k, group in rows.items())
                or any(b-a != sum(quotas.values()) for a, b in zip(before, after, strict=True))):
            raise ValueError('incomplete or overlapping source groups')
        return rows, dict(rejected)


def restore(raw):
    registry = Registry(KK['history'](raw))
    prior = len(registry.vectors)
    candidates = list(KK['ballots'](raw))
    rows, dropped = registry.select(candidates, dict.fromkeys(range(16), 368))
    schools = np.stack(np.split(np.asarray(list(rows.values())), 8, axis=1))
    first = dict(schema='vw-pools-1', published=0, files=KK['FILES'], labels=KK['LABELS'],
                 previous=prior, excluded=dropped, authors=len(registry.authors),
                 threads=len(registry.threads), train=sha256(schools[:, :, :36].tobytes()).hexdigest(),
                 exam=sha256(schools[:, :, 36:].tobytes()).hexdigest())
    record = wire(first) + b'\n'
    if sha256(record).hexdigest() != KK_HASH or record != (HERE/'kk.json').read_bytes():
        raise ValueError('KS original KK inputs or exclusion counts differ')
    return registry, candidates


def reserve(registry, candidates):
    # Both sets compete for authors and threads in the very same sorted scan.
    own_slots = [KK['LABELS'].index(j) for j in (0, 1, 3, 4, 7, 10, 15, 18)]
    other_slots = [k for k in range(16) if k not in own_slots]
    quotas = {slot: 576 if slot in own_slots else 160 for slot in range(16)}
    rows, dropped = registry.select(candidates, quotas)

    def partition(slots):
        return np.stack([np.stack(np.split(np.asarray(rows[k]), 16)) for k in slots], axis=1)
    own, foreign = partition(own_slots), partition(other_slots)
    if (own.shape != (16, 8, 36, 2048) or foreign.shape != (16, 8, 10, 2048)
            or len(registry.authors) != 11776 or len(registry.threads) != 11776):
        raise ValueError('KS school coverage mismatch')
    manifest = dict(kk=KK_HASH, own=sha256(own.tobytes()).hexdigest(),
                    foreign=sha256(foreign.tobytes()).hexdigest(), authors=len(registry.authors),
                    threads=len(registry.threads), excluded=dropped)
    return manifest, own.astype(np.int64), foreign.astype(np.int64)


def observe(model, local, bank, test):
    samples, own, _ = local
    heads = {'own': own}
    for name, head, slots, _ in KR['KL']['variants'](model, local, bank):
        heads[name] = head
        links = slots.tolist()
    for name, head, _ in KR['KQ']['controls'](own, bank):
        heads[name] = head
    more, _ = KR['projection'](samples, own, bank)
    heads.update(more)
    x = KR['features'](own, bank, samples.shape[1], links)
    outcomes, digests = [], []
    for name in KR['METHODS']:
        digests.append(KR['stamp'](heads[name]))
        winners = KR['KQ']['dot'](test, heads[name]).argmax(axis=1)
        outcomes.append({j for j, k in enumerate(winners) if k == j//2})
    effects = [[len(answer-outcomes[0]), len(outcomes[0]-answer)] for answer in outcomes]
    return dict(x=x, effects=effects, heads=digests, own=len(outcomes[0]))


def evaluate(own, foreign, history):
    model = KR['KL']['frozen_model']()
    rows = []
    for seed, (native, other) in enumerate(zip(own, foreign, strict=True), 28300):
        order = Random(f'ks-{seed}').sample(range(8), 8)
        partners = [KR['KQ']['fit'](block)[order] for block in (native[:, :10], other)]
        stream = native[:, 10:]
        for t in range(12):
            n = 2*t+2
            local = KR['KL']['KD']['local_model'](stream[:, :n])
            test = stream[:, n:n+2].reshape(16, 2048)
            for mode, count in [('all', 8), ('half', 4), ('none', 0)]:
                bank = np.vstack((partners[0][:count], partners[1][count:]))
                rows.append(dict(seed=seed, t=t, mode=mode, **observe(model, local, bank, test)))

    # No holdout feedback enters a fit. Pass the seven features alone to each predictor.
    queries = [dict(x=r['x']) for r in rows]
    estimates = [KR['predict'](history, queries, k) for k in (7, 1, 0)]
    decisions = []
    for price in (1, 4):
        for result in estimates:
            values = np.round(result[:, :, 0]-price*result[:, :, 1], 9)
            decisions.append(values.argmax(axis=1))
    return [dict(row, picks=ids.tolist()) for row, ids in zip(rows, np.column_stack(decisions), strict=True)]


def expected(folder, kr_record):
    raw = Path(kr_record).read_bytes()
    previous = json.loads(raw)
    if (sha256(raw).hexdigest() != KR_HASH or previous['schema'] != 'vw-choice-1' or type(previous['published']) is not int
            or previous['published'] != 0 or wire(previous)+b'\n' != raw
            or len(previous['rows']) != 576):
        raise ValueError('KS requires verified KR evidence')
    manifest, own, foreign = reserve(*restore(KK['inputs'](folder)))
    rows = evaluate(own, foreign, previous['rows'])
    return dict(schema='vw-holdout-1', published=0, kr=sha256(raw).hexdigest(),
                data=manifest, rows=rows)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KS source split, frozen policy, head or effect mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: verify_ks.py RECORD ORIGINAL_DIRECTORY KR_JSON')
    verify(Path(sys.argv[1]).read_bytes(), expected(*sys.argv[2:]))
    print('PT11KS OK: 9 sources, 11776 separate authors and threads, 16 schools, 4608 heads')
