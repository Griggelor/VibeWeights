"""Paired test of recipient-side preservation, all admission decisions unmodified."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from siblings11bo import train_line, samples, measure, PARTS, bn
from vibeweights.capsule11bo import export_head
from vibeweights.protect11bo import protect
from vibeweights.population11bn import Population


def trial(x, bank, eyes, old, seed):
    row, parent, direct, _, key, rng, reserve = train_line(
        x, bank, eyes, old, seed, with_reserve=True)
    guarded = parent
    count, shift = 0, 0.
    if key is not None:
        guarded, added, count, shift = protect(parent, export_head(direct, key), reserve)
        copy = Population.decode(guarded.encode())
        copy.forget(added)
        if copy.encode() != parent.encode():
            raise AssertionError('withdrawal')
    a, b = samples(x, old, 40, 50), samples(x, row['voices'], 30, 50)
    order = rng.permutation(900)
    test = np.vstack((a[0], b[0]))[order]
    gold = np.r_[a[1], b[1]][order]
    prior = parent.predict(test)[0].argmax(1) == gold
    scores = guarded.predict(test)[0]
    if not np.array_equal(bn.restart(guarded.encode(), test), scores):
        raise AssertionError('isolated restart')
    row.update(reserve_changes=count, shift=shift, receiver=measure(prior, prior, order),
               direct=measure(prior, direct.predict(test)[0].argmax(1) == gold, order),
               protected=measure(prior, scores.argmax(1) == gold, order))
    row['direct_sha256'] = row.pop('sha256')
    return row


def run(args):
    data, pocket, offset = args
    x, bank = bn.material(data)
    eyes = bn.Pocket.load(pocket)._sensors['digits']
    rows = [trial(x, bank, eyes, old, 27180+offset+i)
            for i, old in enumerate(combinations(range(6), 3))]
    totals = {arm: {part: {field: sum(r[arm][part][field] for r in rows)
                           for field in ('correct','gained','lost')} for part in PARTS}
              for arm in ('receiver','direct','protected')}
    d, p = totals['direct'], totals['protected']
    def net(t):
        return t['third']['gained']-t['third']['lost']
    ok = (net(d) > 0 and 5*net(p) >= 4*net(d)
          and 4*p['prior']['lost'] <= d['prior']['lost']
          and p['old']['lost'] <= d['old']['lost'])
    return dict(passed=ok, strict=ok and not (p['old']['lost'] or p['prior']['lost']),
                changed=sum(r['shift']>0 for r in rows), totals=totals, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--model', type=Path, default=Path('tmp/bm/pocket/model.vwp'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(run, [(args.data, args.model, n) for n in (600, 700)])
    for d in (a, b):
        print(d['passed'], d['changed'], d['totals'])
    with args.out.open('x') as out:
        json.dump({600:a, 700:b}, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
