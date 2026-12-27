"""Check a compact 128-lesson envelope against full recomputations and DJ."""
from hashlib import sha256
import argparse
import json
from pathlib import Path

import numpy as np

import lexical11dj as lab
from vibeweights import native11cr as cr, sparse11dl as sparse
from vibeweights.compact11dl import SparsePreference, pack
from vibeweights.tensor11cn import parse_json


REFERENCE = '8b4426c6d687f6bbe8e67fd9846410df50cc3708c7a2c7b001b7fbf72d0ab791'
PREVIOUS = 'b04e30a28566b8310ba4da39c8aeec8050158208e31457df626462ae20fed6f3'
TEST = list(lab.TEST_VERBS+lab.TEST_NOUNS)


def assess(head):
    scores = [head.score(word) for word in TEST]
    raw = lab.signs(lab.gaps(np.array([s[0] for s in scores])))
    proposed = [sparse.choose(a, b) for a in scores[:32] for b in scores[32:]]
    if lab.tally(raw)['digest'] != REFERENCE:
        raise ArithmeticError('raw preference changed')
    return raw, proposed


def fit(root, *, followup=None):
    train = lab.inventory()+list(lab.TRAIN_NOUNS)
    y = np.r_[np.ones(96), -np.ones(32)]
    file = root/'sparse.vw'
    with lab.Exact(root/'relations.safetensors', lab.DE_PIN) as donor:
        def matrix(words):
            def vector(w):
                ids = cr.encode_words(donor.ranks, w)
                return np.mean([cr.affine8(donor.source, cr.EMBED, 64, i) for i in ids], axis=0, dtype=float)
            return np.stack([vector(w) for w in words])

        taught = matrix(train)
        weights = lab.dj.fit(taught, y)
        tokens = [k.decode() for k in donor.ranks]
        rows = np.empty(len(tokens), dtype=sparse.ROW)
        for start in range(0, len(tokens), 512):
            end = min(start+512, len(tokens))
            batch = {cr.EMBED+'.'+part: donor.source.rows(cr.EMBED+'.'+part, start, end)
                     for part in ('weight', 'scales', 'biases')}
            rows[start:end] = sparse.encode(cr.affine8(batch, cr.EMBED, 64).astype(float) @ weights)
        blob = pack(tokens, rows)
        with file.open('xb') as f:
            f.write(blob)
        pin = sha256(blob).hexdigest()
        head = SparsePreference(file, pin)
        raw, votes = assess(head)
        baseline = {}
        for word in TEST:
            ids = cr.encode_words(donor.ranks, word)
            values = np.stack([cr.affine8(donor.source, cr.EMBED, 64, i) for i in ids])
            baseline[word] = lab.dj.project(values, weights).mean(axis=0)
        old = [lab.dj.choose(baseline[a], baseline[b])
               for a in lab.TEST_VERBS for b in lab.TEST_NOUNS]
        if lab.tally(old)['digest'] != PREVIOUS:
            raise ArithmeticError('original bound drift')
        lost = sum(v is not None and v != w for v, w in zip(old, votes, strict=True))
        # Explicitly solve for all 128 label changes. Test pairs never enter training.
        center = taught.mean(axis=0)
        scale = np.linalg.norm(taught-center)/np.sqrt(len(y))
        z = (taught-center)/scale
        flips = y[:, None]-2*np.diag(y)
        solution = np.linalg.solve(z @ z.T+.1*np.eye(len(y)), flips)
        perturbed = lab.gaps(((matrix(TEST)-center)/scale @ z.T) @ solution)
        valid = np.array([v or 0 for v in votes])
        if (any(x is not None and x != r for x, r in zip(votes, raw, strict=True))
                or not np.isfinite(perturbed).all()
                or np.any((valid[:, None] != 0) & (perturbed*valid[:, None] <= lab.dj.EPS))):
            raise ArithmeticError('unsafe certificate')
        changed = np.any(perturbed*np.array(raw)[:, None] <= lab.dj.EPS, axis=1)
        if changed.sum() != 387:
            raise ArithmeticError('unexpected exact robustness')
        report = dict(pin=pin, de=lab.DE_PIN, tokens=len(tokens), bytes=len(blob), previous=lab.tally(old),
                      raw=lab.tally(raw), current=lab.tally(votes), retained=344-lost, lost=lost,
                      exact_stable=int((~changed).sum()), tested=int(perturbed.size), violations=0,
                      additional=lab.tally([v for v, p in zip(votes, old, strict=True) if p is None]),
                      coverage=valid.astype(bool).sum().item() >= 512)
        if followup is not None:
            followup(root, donor, weights, head, votes, perturbed)
        with (root/'audit.json').open('x') as out:
            json.dump(report, out, sort_keys=True, allow_nan=False)


def run(root, replay):
    if (root/'relations.safetensors').exists() or (root/'preference.vw').exists():
        raise ValueError('detached stage must be free of DJ and DE')
    audit = parse_json((root/'audit.json').read_bytes())
    raw, decisions = assess(SparsePreference(root/'sparse.vw', audit['pin']))
    if lab.tally(raw) != audit['raw'] or lab.tally(decisions) != audit['current']:
        raise ArithmeticError('decision drift')
    lab.emit(root/'sensitivity.json', audit, replay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        fit(args.out)
    else:
        run(args.out, args.stage == 'replay')
