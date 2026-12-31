"""Simultaneous CLINC150 acceptance and rejection with held-out decisions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import intent11jo as source
from vibeweights import reject11jq as lab


def stamp(data):
    return sha256(data).hexdigest()


def panels(corpus, outside, n):
    def groups(split):
        return [rows for theme in corpus[split].values() for rows in theme]

    seen = set()

    def register(row):
        key = sha256(row.astype('<i8', copy=False).tobytes()).digest()
        if key in seen:
            return False
        seen.add(key)
        return True

    train = groups('train')
    repeats = [sum(not register(row) for block in train for row in block[:n])]
    blocks = []
    for split, start, key, size in [('val', 0, 'train', 100), ('val', 8, 'val', 100),
                                    ('test', 16, 'test', 500)]:
        known = np.vstack([v[start:start+8] for v in groups(split)])
        if len(known) != 1200:
            raise ValueError('reused or incomplete known panel')
        novel = np.array(list(map(register, known)))
        repeats.append(int((~novel).sum()))
        others = [row for row in outside[key][:size] if register(row)]
        if not others:
            raise ValueError('no outside requests')
        labels = np.r_[np.repeat(np.arange(150), 8), np.full(len(others), -1)]
        blocks.append((np.vstack([known, others]), labels))
    return train, blocks, repeats, np.r_[novel, np.ones(len(others), dtype=bool)]


def metrics(labels, top, accept):
    known = labels >= 0
    hit = (labels == top) & accept
    errors = (labels != top) & accept & known
    hits = np.bincount(labels[hit], minlength=150)
    rejection = ~known & ~accept
    return dict(correct=int(hit.sum()), wrong=int(errors.sum()),
                lost=int(((labels == top) & ~accept).sum()), rejected=int(rejection.sum()),
                unknown_accepted=int((~known & accept).sum()),
                empty=int((hits == 0).sum()), topics=hits.reshape(10, 15).sum(1).tolist(),
                cross_topic=int((errors & (labels//15 != top//15)).sum()),
                trace=stamp(accept.astype('u1').tobytes()))


def school(groups, blocks, repeats, novel, n, centered):
    bank = lab.prototype(groups, n, centered)
    (train, targets), (val, known), (queries, truth) = blocks
    initial, inputs = lab.describe(bank, train)
    rules = lab.fit(inputs, initial, targets)
    top, features = lab.describe(bank, val)
    levels = lab.levels(features, rules)
    cuts = lab.calibrate(levels, top, known)
    packet = lab.pack(bank, rules, cuts)
    predicted, accepted = lab.infer(packet, queries)
    check, design = lab.describe(bank, queries)
    if not np.array_equal(check, predicted) or not np.array_equal(
            lab.levels(design, rules) >= cuts, accepted):
        raise ArithmeticError('decision drift')
    return dict(n=n, centered=centered, model=stamp(packet), bytes=len(packet), cuts=cuts.tolist(),
                rules=rules.tolist(), top=stamp(predicted.astype('u1').tobytes()),
                repeats=repeats, clean={name: metrics(truth[novel], predicted[novel], mask[novel])
                                        for name, mask in zip(lab.ARMS, accepted.T, strict=True)},
                outside=[int((y < 0).sum()) for _, y in blocks],
                arms={name: metrics(truth, predicted, mask)
                      for name, mask in zip(lab.ARMS, accepted.T, strict=True)})


def run(folder):
    corpus, outsiders = source.corpus(folder), source.outsiders(folder)
    rows = []
    for n in (8, 64):
        data = panels(corpus, outsiders, n)
        for centered in (False, True):
            rows.append(school(*data, n, centered))
    return dict(schema=1, files=source.FILES, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=Path('.'))
    print(json.dumps(run(parser.parse_args().folder), sort_keys=True, separators=(',', ':')))
