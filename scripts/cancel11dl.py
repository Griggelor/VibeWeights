"""Separate improvements from token cancellation and a different 32-byte row."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import sparse11dl as previous
from vibeweights import bounded11dl as codec, native11cr as cr
from vibeweights.compact11dl import BoundedPreference, pack
from vibeweights.tensor11cn import parse_json


lab = previous.lab


def cancelled(head):
    return [head.cancelled(a, b) for a in lab.TEST_VERBS for b in lab.TEST_NOUNS]


def build(root, donor, weights, original, votes, perturbed):
    if lab.tally(votes)['digest'] != '58c98ddeed5385b40dea5173c6c76ad9330e5be623f1c837283616cf87589701':
        raise ArithmeticError('DL baseline changed')
    tokens = [k.decode() for k in donor.ranks]
    rows = np.empty(len(tokens), dtype=codec.ROW)
    for start in range(0, len(tokens), 512):
        end = min(start+512, len(tokens))
        batch = {cr.EMBED+'.'+part: donor.source.rows(cr.EMBED+'.'+part, start, end)
                 for part in ('weight', 'scales', 'biases')}
        rows[start:end] = codec.encode(cr.affine8(batch, cr.EMBED, 64).astype(float) @ weights)
    blob = pack(tokens, rows)
    file = root/'bounded.vw'
    with file.open('xb') as f:
        f.write(blob)
    pin = sha256(blob).hexdigest()
    head = BoundedPreference(file, pin)
    raw, wide = previous.assess(head)

    def verify(proposed):
        signed = np.array([v or 0 for v in proposed])
        if (any(p is not None and p != r for p, r in zip(proposed, raw, strict=True))
                or np.any((signed[:, None] != 0) & (perturbed*signed[:, None] <= lab.dj.EPS))):
            raise ArithmeticError('direction changed under an allowed label perturbation')
        return lab.tally(proposed)

    final = cancelled(head)
    result = dict(pin=pin, de=lab.DE_PIN, tokens=len(rows), bytes=len(blob), tested=int(perturbed.size),
                  raw=lab.tally(raw), previous=lab.tally(votes), cancel_only=verify(cancelled(original)),
                  format_only=verify(wide), both=verify(final), violations=0,
                  lost=sum(p is not None and v is None for p, v in zip(votes, final, strict=True)),
                  additional=lab.tally([v for p, v in zip(votes, final, strict=True) if p is None]),
                  coverage=final.count(None) <= 512)
    with (root/'audit2.json').open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)


def run(root, replay):
    if any((root/k).exists() for k in ('relations.safetensors', 'sparse.vw', 'preference.vw')):
        raise ValueError('prior model still present')
    audit = parse_json((root/'audit2.json').read_bytes())
    head = BoundedPreference(root/'bounded.vw', audit['pin'])
    raw, wide = previous.assess(head)
    if (lab.tally(raw) != audit['raw'] or lab.tally(wide) != audit['format_only']
            or lab.tally(cancelled(head)) != audit['both']):
        raise ArithmeticError('detached prediction drift')
    lab.emit(root/'cancel.json', audit, replay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=('fit', 'run', 'replay'))
    args = parser.parse_args()
    if args.stage == 'fit':
        previous.fit(args.out, followup=build)
    else:
        run(args.out, args.stage == 'replay')
