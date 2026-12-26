"""Matched pair swap study. Labels belong to setup and scoring only."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import time
from types import SimpleNamespace

import numpy as np

from crossmodal11bm import restart, score
from voices11bm import material, pair, split, train
from vibeweights import crossmodal11bm as cm
from vibeweights.pairguard11bm import guarded
from vibeweights.pocket11bm import Pocket
from vibeweights.sensor11bm import unpack
from vibeweights.voices11bm import select


def interventions(target, bank, rng):
    audio, labels, images = pair(*target, bank, rng)
    clean = images['paired']
    source = {r.tobytes(): i for i, r in enumerate(target[0])}
    idx = np.array([source[r.tobytes()] for r in audio])
    if not np.array_equal(np.sort(idx), np.arange(300)) or not np.array_equal(idx//30, labels):
        raise ValueError('unexpected target indices')
    yield None, audio, clean
    for i, j in combinations(range(10), 2):
        shifted = np.where(labels == i, j, np.where(labels == j, i, labels))
        take = np.argsort(idx)[30*shifted + idx%30]
        changed = clean[take]
        if (not np.array_equal(np.sort(take[:200]), np.arange(200))
                or not np.array_equal(np.sort(take[200:]), np.arange(200, 300))
                or not np.array_equal(np.any(changed != clean, axis=1), np.isin(labels, [i,j]))
                or not np.array_equal(labels[take], shifted)
                or ((i,j) == (2,3) and not np.array_equal(changed, images['swap']))):
            raise RuntimeError('intervention drift')
        yield [i, j], audio, changed


def outcome(model, quarters, test, gold, before, swap, reboot=False):
    record = cm.encode(model)
    votes = model.scores(test)
    if reboot and not np.array_equal(votes, restart(record, test)):
        raise RuntimeError('isolated restart drift')
    row = dict(quarters=quarters, sha256=sha256(record).hexdigest())
    for key, sl in [('new', slice(0,200)), ('old', slice(200,None))]:
        row[key] = score(votes[sl], gold[sl], before[sl])
        if swap:
            sub = np.isin(gold[sl], swap)
            if int(sub.sum()) != (40 if key == 'new' else 100):
                raise RuntimeError('pair size')
            row[key+'_pair'] = score(votes[sl][sub], gold[sl][sub], before[sl][sub])
    return row


def partial_study(x, bank, digits, ref):
    # Exploratory, only odd capture numbers in the two selected classes.
    seed = ref['seed']
    training, reserve, old, target, new = split(x, seed-1)
    init, order = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(2))
    blob = train(*training, seed, init)
    if sha256(blob).hexdigest() != ref['source_sha256']:
        raise RuntimeError('different speaker model')
    ear = unpack(blob)
    pocket = SimpleNamespace(_sensors={'speech':ear, 'digits':digits})
    test, gold = np.vstack((new[0], old[0])), np.r_[new[1], old[1]]
    prior = ear.scores(test).argmax(1) == gold
    trials = interventions(target, bank, order)
    _, audio, clean = next(trials)
    slots = {r.tobytes():j%30 for j,r in enumerate(target[0])}
    keep = np.array([slots[r.tobytes()]%2 == 0 for r in audio])
    paired, _ = guarded(pocket, audio, clean, reserve)
    trained = paired.scores(test).argmax(1) == gold
    rows = []
    for swap, _, full in trials:
        images = np.where(keep[:,None], clean, full)
        changed = np.any(images != clean, axis=1)
        if (changed[:200].sum(), changed[200:].sum()) != (20, 10):
            raise RuntimeError('partial setup drift')
        model, decision = guarded(pocket, audio, images, reserve)
        result = outcome(model, decision['quarters'], test, gold, prior, swap)
        correct = model.scores(test).argmax(1) == gold
        mask = np.isin(gold[:200], swap)
        losses = int(sum(mask & prior[:200] & trained[:200] & ~correct[:200]))
        rows.append(dict(seed=seed, swap=swap, step=decision['quarters'],
                         blocked=bool(decision['flags']), losses=losses, result=result))
    return rows


def run(x, bank, digits, ref):
    seed = ref['seed']
    training, reserve, old, target, new = split(x, seed-1)
    init, order = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(2))
    blob = train(*training, seed, init)
    if sha256(blob).hexdigest() != ref['source_sha256']:
        raise RuntimeError('different speaker model')
    ear = unpack(blob)
    original = cm.encode(ear)
    pocket = SimpleNamespace(_sensors={'speech':ear, 'digits':digits})
    test, gold = np.vstack((new[0], old[0])), np.r_[new[1], old[1]]
    before = ear.scores(test).argmax(1) == gold
    base = outcome(ear, 0, test, gold, before, None)
    if base['sha256'] != ref['results']['base']['sha256']:
        raise RuntimeError('different transfer')
    rows = []
    for swap, audio, images in interventions(target, bank, order):
        model, decision = guarded(pocket, audio, images, reserve)
        kind = 'swap_select' if swap else 'paired_select'
        step = decision['quarters']
        filtered = outcome(model, step, test, gold, before, swap, not swap and step > 0)
        control, info = select(pocket, audio[:200], images[:200], reserve, audio[200:], images[200:])
        plain = outcome(control, info['quarters'], test, gold, before, swap)
        if swap in (None, [2,3]):
            expected = ref['results'][kind]
            if (plain['quarters'] != expected['info']['quarters']
                    or any(plain[k] != expected[k] for k in ('sha256','new','old'))):
                raise RuntimeError('unmatched control')
        if (cm.encode(ear) != original or (step == 0 and model is not ear)
                or (not decision['flags'] and filtered != plain)
                or (decision['flags'] and step != 0)):
            raise RuntimeError('gate or donor drift')
        rows.append(dict(swap=swap, flags=decision['flags'], plain=plain, guarded=filtered))
    return dict(seed=seed, base=base, clean=rows[0], swaps=rows[1:])


def summary(runs):
    clean = [r['clean'] for r in runs]
    swaps = [s for r in runs for s in r['swaps']]
    if len(swaps) != 270 or len(clean) != 6:
        raise RuntimeError('incomplete challenge')

    def describe(rows, changed):
        fields = ('new','old','new_pair','old_pair') if changed else ('new','old')
        obs = dict(flagged=sum(bool(r['flags']) for r in rows),
                   reciprocal=sum(any(f['reciprocal'] for f in r['flags']) for r in rows),
                   prevented=sum(bool(r['flags'] and r['plain']['quarters']) for r in rows))
        for arm in ('plain','guarded'):
            totals = dict(steps=sum(bool(r[arm]['quarters']) for r in rows))
            for field in fields:
                counts = {k:sum(r[arm][field][k] for r in rows)
                          for k in ('correct','lost','gained','confident_errors')}
                counts['with_losses'] = sum(r[arm][field]['lost'] > 0 for r in rows)
                totals[field] = counts
            obs[arm] = totals
        return obs

    a, b = describe(clean, False), describe(swaps, True)
    return dict(clean=a, swaps=b, restarts=a['guarded']['steps'],
                passed=a['prevented'] <= 1 and not b['guarded']['new_pair']['lost'],
                no_swap_steps=b['guarded']['steps'] == 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--model', type=Path, default=Path('tmp/bm/pocket/model.vwp'))
    parser.add_argument('--voices', type=Path, default=Path('tmp/bm/voices.json'))
    parser.add_argument('--out', type=Path, default=Path('tmp/bm/pairguard.json'))
    parser.add_argument('--partial', action='store_true', help='exploratory half swaps only')
    args = parser.parse_args()
    start = time.perf_counter()
    ref = json.loads(args.voices.read_bytes())
    files = {f:sha256((args.data/f).read_bytes()).hexdigest() for f in ('digits.npz','speech.npz')}
    if files != ref['files'] or [r['seed'] for r in ref['runs']] != list(range(1,7)):
        raise RuntimeError('unmatched reference')
    x, bank = material(args.data)
    digits = Pocket.load(args.model)._sensors['digits']
    if args.partial:
        rows = [v for r in ref['runs'] for v in partial_study(x, bank, digits, r)]
        result = dict(blocked=sum(v['blocked'] for v in rows),
                      changed=sum(bool(v['step']) for v in rows),
                      lost_new_pair=sum(bool(v['result']['new_pair']['lost']) for v in rows),
                      extra_losses=sum(v['losses'] > 0 for v in rows))
    else:
        rows = [run(x, bank, digits, r) for r in ref['runs']]
        result = summary(rows)
    print(json.dumps(result, allow_nan=False))
    result.update(files=files, model=sha256(args.model.read_bytes()).hexdigest(),
                  runs=rows, seconds=time.perf_counter()-start)
    with args.out.open('x', encoding='utf8') as fp:
        json.dump(result, fp, allow_nan=False, separators=(',',':'))
        fp.write('\n')


if __name__ == '__main__':
    main()
