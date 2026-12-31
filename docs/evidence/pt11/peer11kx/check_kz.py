"""Reconstruct the PT11KZ ledger solely from the pinned KR and KS archives.

This checks the required number of predictions. Actual live calls are also
counted at the classifier boundary in the experiment and its integration test.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import pstdev
import sys


HERE = Path(__file__).resolve().parents[1] / 'lease11kk'
KR = '6ef9d460c61a514f7cd8a9d854d0bd83af233660ebe9459355047820726c423c'
KS = '9bbc9d54d0923b28b3db46d15eadb7b48610d0cd092a27ddb9b014447430f737'
SCHOOLS = range(16)
PRIMARY = ('all', 'half', 'none', 'rise', 'fall')
PROFILES = (*PRIMARY, 'expiry', 'recall')
RANDOM = [f'random{i}' for i in range(16)]
FIXED = ('local', 'half', 'age', 'kr')
ARMS = ('learned', 'frozen', 'doubling', 'full', *FIXED, *RANDOM)


def read(name, digest):
    raw = (HERE / name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError('unexpected KZ reference')
    return json.loads(raw)['rows']


def prior(train, school, price):
    # Compute scalar distances on the original integer columns, without NumPy.
    distribution = {}
    for t in range(12):
        rows = [r for r in train if r['t'] == t and r['x'][6]]
        scales = [pstdev(col) or float('inf') for col in zip(*(r['x'][1:] for r in rows))]
        for key, row in school.items():
            if row['t'] != t:
                continue
            weights = []
            for r in rows:
                d = sum(((a-b)/s)**2 for a, b, s in
                        zip(r['x'][1:], row['x'][1:], scales, strict=True))
                repairs, harms = r['effects'][2]
                weights.append((repairs - price * harms, 1/(1+d)))
            total = sum(w for _, w in weights)
            distribution[key] = [(v, w/total) for v, w in weights]
    return distribution


def episode(school, distribution, price, lag, profile, name, quotas):
    # Split the stream into independent version intervals. Select past lessons
    # by timestamp instead of emulating mutable gates or delayed callbacks.
    modes = {'rise': ('none', 'all'), 'fall': ('all', 'none'),
             'recall': ('all', None), 'expiry': ('all', None)}.get(profile, (profile, profile))
    stats = [Counter() for _ in SCHOOLS]
    for t in range(12):
        if t == 0 or t == 6 and modes[0] != modes[1]:
            paid = [[] for _ in SCHOOLS]
            gap = [1] * 16
            due = [0] * 16
        end = 6 if modes[0] != modes[1] and t < 6 else 12
        mode = modes[t//6]
        keys = [(i, t, mode or 'all') for i in SCHOOLS]
        eligible = [i for i in SCHOOLS if mode and
                    school[keys[i]]['heads'][0] != school[keys[i]]['heads'][2]]
        sample = (Random(f'kz-{name}-{t}').sample(eligible, quotas[t])
                  if name in RANDOM else [])
        for i in SCHOOLS:
            key = keys[i]
            row = school[key]
            method, check = 0, False
            if mode and name in FIXED:
                j = 3 * int(price == 4)
                method = {'local': 0, 'half': 2, 'age': row['picks'][j+1],
                          'kr': row['picks'][j]}[name]
            elif i in eligible:
                available = [v for when, v in paid[i] if when + lag < t]
                outcomes = distribution[key]
                score = 4 * sum(v * w for v, w in outcomes) + sum(available)
                method = 2 if round(score, 9) > 0 else 0
                if name == 'learned':
                    changes = sum(w * abs(v+score) for v, w in outcomes
                                  if ((v+score) > 0) == (method == 0))
                    horizon = max(0, (5 if profile == 'expiry' else 11) - t - lag)
                    check = round(changes * horizon / (5+len(available)), 9) > .25
                    quotas[t] += int(check)
                elif name == 'doubling':
                    check = t >= due[i]
                else:
                    check = name == 'full' or i in sample
                if check:
                    repairs, harms = row['effects'][2]
                    value = repairs - price * harms
                    paid[i].append((t, value))
                    gap[i] = 1 if value > 0 else 2 * gap[i]
                    due[i] = t + max(lag + 1, gap[i])
            r, h = row['effects'][method]
            stats[i].update(n=16, correct=row['own']+r-h, repairs=r, harms=h,
                            assisted=16 * int(method != 0), blocked=16 * int(mode is None),
                            observed=16 * (1+check), extra=16 * check,
                            stale=int(check and t+lag >= end), credited=int(check and t+lag < end),
                            net64=64*(r-price*h) - 16*check)
    return stats


def total(scores):
    counts = Counter()
    for item in scores:
        counts.update(item)
    return dict(counts)


def compare(school, distribution, price, lag):
    by_arm, by_profile = {}, {}
    observations = 0
    for profile in PROFILES:
        quotas = Counter()
        for name in ARMS:
            result = episode(school, distribution, price, lag, profile, name, quotas)
            observations += sum(s['observed'] for s in result)
            if name == 'learned':
                by_profile[profile] = total(result)
            if profile in PRIMARY:
                records = by_arm.setdefault(name, [Counter() for _ in SCHOOLS])
                for i in SCHOOLS:
                    records[i].update(result[i])
    table = {}
    for name in (*[k for k in ARMS if k not in RANDOM], 'random'):
        names = RANDOM if name == 'random' else [name]
        deltas = [sum(by_arm['learned'][i]['net64'] - by_arm[a][i]['net64'] for a in names)
                  for i in SCHOOLS]
        table[name] = dict(totals=total(s for a in names for s in by_arm[a]),
                           repetitions=len(names), delta64=sum(deltas),
                           wins=sum(d > 0 for d in deltas), losses=sum(d < 0 for d in deltas),
                           rest64=sum(deltas)-sum(sorted(deltas, reverse=True)[:2]))
    values = [total(by_arm[a])['net64'] for a in RANDOM]
    table['random']['range64'] = [min(values), max(values)]
    return dict(price=price, delay=lag, primary=table, learned_by_profile=by_profile), observations


def expected():
    train = read('kr.json', KR)
    school = {(r['seed']-28300, r['t'], r['mode']): r for r in read('ks.json', KS)}
    # Once per school, lesson, offer and distinct method index, even if two
    # methods coincidentally have identical heads. No replication by policy.
    audits = sum(16 * len({0, 2, *r['picks'][:2], *r['picks'][3:5]}) for r in school.values())
    comparisons, observed = [], 0
    for price in (1, 4):
        distribution = prior(train, school, price)
        for lag in (0, 2):
            entry, count = compare(school, distribution, price, lag)
            observed += count
            comparisons.append(entry)
    return dict(schema='vw-query-1', published=0, ks=KS, kr=KR, schools=16, questions=3072,
                comparisons=comparisons, observed_predictions=observed, audit_predictions=audits)


def verify(raw, record):
    canonical = json.dumps(record, sort_keys=True, separators=(',', ':')).encode('ascii') + b'\n'
    if raw != canonical:
        raise ValueError('KZ mismatch in cohort, decisions, delayed feedback, effects or costs')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: check_kz.py KZ_JSON')
    result = expected()
    verify(Path(sys.argv[1]).read_bytes(), result)
    print('PT11KZ OK', result['observed_predictions'], 'observed,',
          result['audit_predictions'], 'audit predictions')
