"""Three generations, one adoption per generation, a separate fresh successor."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import process_time_ns

import numpy as np

from siblings11bo import bn, founder, samples
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.crossmodal11bm import instructed
from vibeweights.expert11bn import Specialist, boundary
from vibeweights.exchange11bs import ARMS, Experience, Handoff, exchange
from vibeweights.population11bn import Population
from vibeweights.voices11bm import fraction


def paired(hits):
    if hits.shape != (600,):
        raise ValueError('expected three whole voice blocks')
    # Deliberately offset the second sample so the two labels differ in every pair.
    return sum(int((block & np.roll(hits.reshape(3, 200)[(i+1) % 3], 37)).sum())
               for i, block in enumerate(hits.reshape(3, 200)))


def prepare(x, old, seed, side=None):
    rng = np.random.default_rng(seed)
    newcomers = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    stock, stock_y = samples(x, old, 30, 40)
    order = rng.permutation(300)
    reserve = stock[order[:250]]
    if side is not None:
        # Keep both private old check sets disjoint from every fit in this probe.
        order = np.random.default_rng(55000+seed % 1000).permutation(300)
        reserve = stock[order[:210]]
    root = founder(samples(x, old, 0, 30), seed, rng)
    base = Population.decode(root).base
    local = [base]*3
    for g in range(3):
        start = process_time_ns()
        offers = []
        for i, voice in enumerate(newcomers):
            start_i = 6*g + (0 if side is None else side*3)
            block = samples(x, [voice], start_i, start_i+(6 if side is None else 3))
            seen = samples(x, [voice], 0, 6*g+6)[0]
            if side is not None:
                seen = seen.reshape(10, g+1, 2, 3, 480)[:, :, side].reshape(-1, 480)
            gate = boundary(seen, reserve)
            target, _ = instructed(local[i], *block)
            pair = []
            for step in (2, 4):
                child = Population.decode(root)
                member = Specialist(base, fraction(local[i], target, step), gate)
                key = child.add(member)
                pair.append(export_head(child, key))
            offers.append(pair)
            local[i] = target
        ns = process_time_ns() - start
        j = 18+4*g + (0 if side is None else 2*side)
        a, b = samples(x, newcomers, j, j+(4 if side is None else 2))
        k = (250 if side is None else 210+45*side) + 15*g
        check = order[k:k+15]
        yield (root, newcomers, offers, np.vstack((a, stock[check])), np.r_[b, stock_y[check]],
               int(rng.integers(3)), ns)


def individual(record, test, y):
    p = Population.decode(record)
    return paired(p.predict(test)[0].argmax(1) == y)


def series(x, old, seed, inherited=None, side=None):
    pupils = {}
    measurements = []
    arms = (ARMS if side is None else ('inherited',)) if inherited is None else ('inherited', 'current', 'reset')
    for g, event in enumerate(prepare(x, old, seed, side)):
        root, voices, pairs, check, labels, draw, elapsed = event
        entries = {}
        for arm in arms:
            initial = inherited if inherited is not None and arm == 'inherited' else Experience().encode()
            state = pupils.get(arm, Handoff.pack(root, (None,)*3, initial))
            start = process_time_ns()
            pupils[arm], decision = exchange(state, pairs, check, labels,
                                             'inherited' if arm == 'reset' else arm, draw)
            weights, slots, history = pupils[arm].unpack()
            decision['cpu_ns'] = process_time_ns()-start
            entries[arm] = dict(decision, size=len(weights), active=len(Population.decode(weights).keys),
                                record=sha256(weights).hexdigest(),
                                experience=list(vars(Experience.decode(history)).values()))
        # End tests are never passed to exchange, proposals or history.
        a, b = samples(x, old, 40, 50)
        c, d = samples(x, voices, 30, 50)
        test, gold = np.vstack((a, c)), np.r_[b, d]
        frozen = Population.decode(root).predict(test)[0].argmax(1) == gold
        for arm, saved in pupils.items():
            weights, slots, _ = saved.unpack()
            group = Population.decode(weights)
            scores = group.predict(test)[0]
            if g == 2 and not np.array_equal(bn.restart(weights, test), scores):
                raise AssertionError('restart drift')
            hits = scores.argmax(1) == gold
            entries[arm].update(old=int(hits[:300].sum()), lost=int((frozen[:300] & ~hits[:300]).sum()),
                                new=int(hits[300:].sum()), pairs=paired(hits[300:]),
                                voices=hits[300:].reshape(3, 200).sum(1).tolist())
            if g == 2:
                solos = [paired(frozen[300:])]
                for capsule in [pair[1] for pair in pairs] + [export_head(group, k) for k in group.keys]:
                    solo, _ = import_head(Population.decode(root), capsule)
                    solos.append(individual(solo.encode(), c, d))
                entries[arm]['best_single'] = max(solos)
        measurements.append(dict(generation=g+1, arms=entries, draw=draw, provider_ns=elapsed,
                                 wire=sum(len(cap) for pair in pairs for cap in pair)))
    return (dict(seed=seed, old=old, voices=voices, generations=measurements),
            pupils['inherited'].experience)


def total(rows):
    if len(rows) != 20 or [tuple(r['old']) for r in rows] != list(combinations(range(6), 3)):
        raise ValueError('incomplete splits')
    result = []
    for generation in range(3):
        cells = [r['generations'][generation]['arms'] for r in rows]
        fields = ('old', 'lost', 'new', 'pairs', 'active') + (('best_single',) if generation == 2 else ())
        result.append({a: {k: sum(c[a][k] for c in cells) for k in fields} for a in cells[0]})
    return result


def run(x, separate=False):
    first, fresh = [], []
    for i, old in enumerate(combinations(range(6), 3)):
        one, policy = series(x, old, 32000+i, side=0 if separate else None)
        other, _ = series(x, old, 33000+i, policy, side=1 if separate else None)
        first.append(one)
        fresh.append(other)
    a, b = total(first), total(fresh)
    choice = a[-1]['inherited']
    if separate:
        return dict(extra=True, primary=a, transfer=b, rows=first, fresh=fresh)
    ok = (choice['new'] >= 120 + max(a[-1][arm]['new'] for arm in ARMS[1:])
          and choice['lost'] <= 30 and choice['pairs'] > choice['best_single']
          and b[-1]['inherited']['new'] > b[-1]['current']['new'])
    return dict(passed=ok, primary=a, transfer=b, rows=first, fresh=fresh)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--separate', action='store_true')
    args = parser.parse_args()
    result = run(bn.material(args.data)[0], args.separate)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(result, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
    print(result.get('passed'), result['primary'][-1], result['transfer'][-1])
