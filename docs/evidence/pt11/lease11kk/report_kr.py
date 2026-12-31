"""Recount KR from KL/KQ answers. Only the next lesson of each stage is scored."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

METHODS = ('own', 'quarter', 'half', 'kd', 'mutual', 'full', 'single', 'project')
POLICIES = ('learned', 'age', 'blind')
COLUMNS = tuple(product(('past', 'loo'), (1, 4), POLICIES))
MODES = ('all', 'half', 'none')
SEEDS = range(28100, 28108)


def read(folder, name, schema):
    raw = (folder/(name+'.json')).read_bytes()
    obj = json.loads(raw)
    if (type(obj) is not dict or obj.get('schema') != schema or type(obj.get('published')) is not int
            or obj['published'] != 0 or raw != json.dumps(
                obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')+b'\n'):
        raise ValueError('invalid canonical '+name+' archive')
    return obj, sha256(raw).hexdigest()


def answers(record, offset):
    values = record[1][offset:offset+16]
    if len(values) != 16 or any(type(x) is not int or not 0 <= x < 8 for x in values):
        raise ValueError('incomplete lesson')
    return sum(1 << i for i, x in enumerate(values) if x == i//2)


def effects(a, b):
    return (b & ~a).bit_count(), (a & ~b).bit_count()


def load(folder):
    kl, h = read(folder, 'kl', 'vw-window-1')
    kq, g = read(folder, 'kq', 'vw-projection-1')
    kr, _ = read(folder, 'kr', 'vw-choice-1')
    if kq['kl'] != h or kr['kq'] != g:
        raise ValueError('incompatible KL/KQ/KR lineage')
    schools = list(product(SEEDS, (0, 1)))
    for source in (kl, kq):
        if ([(s['seed'], s['side']) for s in source['schools']] != schools
                or any(len(s['stages']) != 13 for s in source['schools'])):
            raise ValueError('unexpected school or stage')
    result = []
    order = product(SEEDS, (0, 1), range(12), MODES)
    for (seed, side, t, mode), row in zip(order, kr['rows'], strict=True):
        if (type(row) is not dict or set(row) != {'seed', 'side', 't', 'mode', 'x', 'picks', 'effects', 'signs'}
                or (row['seed'], row['side'], row['t'], row['mode']) != (seed, side, t, mode)
                or any(type(row[k]) is not int for k in ('seed', 'side', 't'))
                or type(row['x']) is not list or len(row['x']) != 7
                or any(type(x) is not int or abs(x) >= 2**53 for x in row['x'])
                or row['x'][0] != 2+2*t or not 0 <= row['x'][1] <= 8 or row['x'][4] < 0
                or type(row['picks']) is not list or len(row['picks']) != len(COLUMNS)
                or any(type(i) is not int or i not in range(8) for i in row['picks'])
                or (seed == 28100 and any(row['picks'][:6]))):
            raise ValueError('invalid KR position, features or choice')
        idx = 2*(seed-28100)+side
        stage = kl['schools'][idx]['stages'][t]
        older = dict(own=stage['own'], **stage['cases'][mode]['scores'])
        newer = kq['schools'][idx]['stages'][t][mode]
        if row['x'][6] != sum(i >= 0 for i in stage['cases'][mode]['ids']):
            raise ValueError('incompatible KL assignments')
        signs = row['signs']
        if (type(signs) is not list or len(signs) != 8
                or any(type(v) is not str or len(v) != 8 or set(v)-set('+-0') for v in signs)
                or [8-v.count('0') for v in signs] != newer['project'][2]):
            raise ValueError('incompatible KQ supports')
        heads = [(older if i < 4 else newer)[name] for i, name in enumerate(METHODS)]
        masks = [answers(r, 80 if i < 4 or t == 0 else 0) for i, r in enumerate(heads)]
        pairs = [list(effects(masks[0], b)) for b in masks]
        if (row['effects'] != pairs or any(type(x) is not int for pair in row['effects'] for x in pair)):
            raise ValueError('KR effects differ from KL/KQ answers')
        result.append(dict(row, masks=masks, changed=[r[0] != heads[0][0] for r in heads],
                           group=(seed, side, mode)))
    return result


def supports(rows):
    """Count donor transitions and coefficient changes separately."""
    counts, previous = Counter(), {}
    for row in rows:
        key = row['group']
        for before, after in zip(previous.get(key, ()), row['signs']):
            a = {i for i, x in enumerate(before) if x != '0'}
            b = {i for i, x in enumerate(after) if x != '0'}
            flips = sum(before[i] != after[i] for i in a & b)
            counts['transitions'] += 1
            counts['on'] += not a and bool(b)
            counts['off'] += bool(a) and not b
            counts['different_targets'] += a != b
            counts['different_while_active'] += bool(a and b and a != b)
            counts['different_same_width'] += a != b and len(a) == len(b)
            counts['targets_added'] += len(b-a)
            counts['targets_removed'] += len(a-b)
            counts['retained'] += len(a & b)
            counts['flips'] += flips
            counts['positive_to_negative'] += sum(before[i] == '+' and after[i] == '-' for i in a & b)
            counts['negative_to_positive'] += sum(before[i] == '-' and after[i] == '+' for i in a & b)
            counts['rows_with_flips'] += flips > 0
            counts['flips_unchanged_support'] += flips if a == b else 0
        previous[key] = row['signs']
    return dict(counts)


def tally(rows, choices, price):
    score, usage, prior, switches = Counter(), Counter(), {}, Counter()
    r = h = changed = 0
    for row, i in zip(rows, choices, strict=True):
        usage[i] += 1
        changed += row['changed'][i]
        won, lost = row['effects'][i]
        r += won
        h += lost
        score[row['seed']] += won-price*lost
        key = row['group']
        old = prior.get(key, i)
        if i != old:
            # The counterfactual keeps the old method on the CURRENT head and batch.
            a, b = row['effects'][old]
            delta = (won-price*lost)-(a-price*b)
            switches['better' if delta > 0 else 'worse' if delta < 0 else 'equal'] += 1
            switches['delta'] += delta
            fix, harm = effects(row['masks'][old], row['masks'][i])
            switches['fix'] += fix
            switches['harm'] += harm
        prior[key] = i
    return [score[s] for s in SEEDS], r, h, [usage[i] for i in range(8)], changed, switches


def compare(rows, training, price, mode):
    # The oracle knows the entire future of one delivered source on one school side.
    payoff = Counter()
    for row in rows:
        for i, (r, h) in enumerate(row['effects']):
            payoff[row['group'], i] += r-price*h
    groups = {r['group'] for r in rows}
    oracle = {g: max(range(8), key=lambda i: payoff[g, i]) for g in groups}
    methods = {k: [r['picks'][COLUMNS.index((training, price, k))] for r in rows] for k in POLICIES}
    methods.update({name: [i]*len(rows) for i, name in enumerate(METHODS)})
    methods['hindsight'] = [oracle[r['group']] for r in rows]
    local = sum(r['masks'][0].bit_count() for r in rows)
    print(mode, training, 'price', price, 'n', 16*len(rows),
          'correct repairs harms R-price*H | learned minus method, wins ties losses rest school_deltas')
    for name, picks in methods.items():
        scores, r, h, usage, changed, switches = tally(rows, picks, price)
        if name == 'learned':
            primary = scores
            print('  learned_net_by_school', scores)
        d = [a-b for a, b in zip(primary, scores, strict=True)]
        print(name, local+r-h, r, h, sum(scores), '|', sum(d), sum(x > 0 for x in d), d.count(0),
              sum(x < 0 for x in d), sum(sorted(d)[:-2]), d)
        if name in POLICIES:
            changes = [switches[k] for k in ('better', 'equal', 'worse')]
            print('  batches', usage, 'changed_heads', changed, 'switches', sum(changes),
                  'better equal worse', *changes, 'delta', switches['delta'],
                  'fixed harmed vs previous', switches['fix'], switches['harm'])


def report(folder):
    rows = load(folder)
    print('Batches by method:', *METHODS)
    print('One chosen forecast per request. Counts refer to each protocol, not elapsed time.',
          'Historical rows include each (school, side, offer, stage) used in any fit only once.')
    print('All-arm audit:', 8*len(rows), 'heads,', 128*len(rows), 'answers.',
          'Features:', len(rows), 'sets of 8x8 scores. These counts overlap the fitting history.')
    group = len(rows)//len(SEEDS)
    for training in ('past', 'loo'):
        sizes = [(s-28100 if training == 'past' else 7)*group for s in SEEDS]
        prior = (7 if training == 'past' else 8)*group
        print(training, 'fit_rows_by_school', sizes, 'distinct_history_rows', prior,
              'history_local_answers', prior*16, 'history_other_answers', prior*16*7,
              'choices', len(rows), 'current_answers', len(rows)*16)
    for mode in ('balanced', *MODES):
        subset = [r for r in rows if mode == 'balanced' or r['mode'] == mode]
        print('offer', mode, 'KQ target changes', supports(subset))
        for training, price in product(('past', 'loo'), (1, 4)):
            compare(subset, training, price, mode)


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: report_kr.py [DIRECTORY]')
    report(Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).resolve().parent)
