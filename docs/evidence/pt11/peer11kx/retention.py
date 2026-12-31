"""LJ paired audit. The 288 fixed questions are never pooled across checkpoints."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


MODES = ('all', 'half', 'none')
DETACHED = ('own', 'early', 'selected', 'partial', 'shifted')
ARMS = ('latest', *DETACHED, 'live')
PRIMARY = ('later', 'fixed10')
GROUPS = range(6)
DIGEST = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'


def _wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _checked(record):
    if (set(record) != {'schema', 'published', 'rows', 'data'}
            or record['schema'] != 'vw-transfer-1' or type(record['published']) is not int
            or record['published'] != 0 or type(record['rows']) is not list
            or len(record['rows']) != 198):
        raise ValueError('LJ incomplete or invalid archive')
    data = record['data']
    if (data.get('ky') != '6da4daf7df2a153790b96b9ee65b7dc1a4eaf59b1679de1077c5c3a226934530'
            or any(type(data.get(k)) is not int or data[k] != 17752 for k in ('authors', 'threads'))):
        raise ValueError('LJ unexpected source lineage')
    index, slots, baseline, heads = {}, {}, {}, {}
    layout = product(GROUPS, MODES, range(11))
    for row, (f, mode, t) in zip(record['rows'], layout, strict=True):
        if (set(row) != {'f', 'mode', 't', 'ids', *ARMS}
                or type(row['f']) is not int or type(row['t']) is not int
                or (row['f'], row['mode'], row['t']) != (f, mode, t)):
            raise ValueError('LJ unexpected school, mode or checkpoint')
        ids = row['ids']
        if (type(ids) is not list or len(ids) != 6
                or any(type(j) is not int or not -1 <= j < 6 for j in ids)
                or len(set(ids)-{-1}) != 6-ids.count(-1)
                or slots.setdefault((f, mode), ids) != ids):
            raise ValueError('LJ invalid or changing initial assignment')
        if baseline.setdefault((f, t), row['own']) != row['own']:
            raise ValueError('LJ local reference changed between offers')
        for arm in ARMS:
            metric = row[arm]
            if (type(metric) is not dict or set(metric) != {'head', 'fixed', 'later'}
                    or type(metric['head']) is not str or not re.fullmatch('[a-f0-9]{64}', metric['head'])
                    or heads.setdefault((f, t, metric['head']), metric) != metric):
                raise ValueError('LJ inconsistent head or paired answers')
            for key, n in [('fixed', 48), ('later', 12)]:
                values = metric[key]
                if key == 'later' and t == 10:
                    if values is not None:
                        raise ValueError('LJ nonexistent final lesson')
                    continue
                if (type(values) is not list or len(values) != 3 or
                        any(type(k) is not int or not 0 <= k <= n for k in values)):
                    raise ValueError('LJ malformed outcomes')
                hits, repairs, harms = values
                local = row['own'][key][0]
                if (hits != local+repairs-harms or repairs > n-local or harms > local
                        or arm == 'own' and (repairs or harms)):
                    raise ValueError('LJ impossible paired comparison')
        index[f, mode, t] = row
    return index


def _summary(index, mode, key, steps):
    """Changes are paired to the same local head, also for the price-four contrast."""
    result = {}
    for arm in ARMS:
        groups = [list(map(sum, zip(*(index[f, mode, t][arm][key] for t in steps), strict=True)))
                  for f in GROUPS]
        h, r, s = map(sum, zip(*groups, strict=True))
        result[arm] = dict(hits=h, repairs=r, harms=s, groups=groups)
    for name, price in (('p1', 1), ('p4', 4)):
        scores = {k: [r-price*s for _, r, s in v['groups']] for k, v in result.items()}
        for arm, values in scores.items():
            differences = [a-b for a, b in zip(scores['latest'], values, strict=True)]
            wins, losses = sum(d > 0 for d in differences), sum(d < 0 for d in differences)
            rest = sum(sorted(differences)[:-2])
            delta = sum(differences)
            result[arm][name] = dict(score=sum(values), delta=delta, differences=differences,
                                     wins=wins, losses=losses, rest=rest,
                                     passed=delta > 0 and wins > losses and rest > 0)
    return result


def stats(record):
    index = _checked(record)
    results = {}
    for mode in MODES:
        phases = {'later': _summary(index, mode, 'later', range(10))}
        for key, count in [('fixed', 11), ('later', 10)]:
            for t in range(count):
                phases[key+str(t)] = _summary(index, mode, key, [t])
        results[mode] = phases
    conditions = {}
    for price in ('p1', 'p4'):
        controls = {arm: all(results['all'][phase][arm][price]['passed'] for phase in PRIMARY)
                    for arm in DETACHED}
        foreign = all(results['none'][phase]['own'][price]['delta'] >= 0 for phase in PRIMARY)
        conditions[price] = dict(main=controls['own'], best_detached=all(controls.values()),
                                 foreign=foreign, broad=controls['own'] and foreign,
                                 controls=controls)
    return dict(questions=1008, results=results, conditions=conditions)


def report(summary):
    print('LJ · 720 laufende und 288 feste Fragen. Gruppen 0–5 in Archivfolge.')
    print('Differenzen je Gruppe und Rest beziehen sich auf latest minus Vergleich.')
    for price in ('p1', 'p4'):
        print('Schadenpreis', price[1], '·', summary['conditions'][price])
        print('Lage Phase Weg Treffer Reparaturen Schäden Saldo Differenz Siege Niederlagen Rest Gruppen')
        for mode, phases in summary['results'].items():
            for phase in ('later', 'later0', 'later9', 'fixed0', 'fixed10'):
                for arm, item in phases[phase].items():
                    c = item[price]
                    print(mode, phase, arm, item['hits'], item['repairs'], item['harms'],
                          c['score'], c['delta'], c['wins'], c['losses'], c['rest'], c['differences'])
            print(mode, '· latest gegen lokal auf denselben festen Fragen, Stand 0–10')
            print([phases['fixed'+str(t)]['own'][price]['delta'] for t in range(11)])


if __name__ == '__main__':
    raw = Path(__file__).with_name('lj.json').read_bytes()
    record = json.loads(raw)
    if _wire(record)+b'\n' != raw or sha256(raw).hexdigest() != DIGEST:
        raise ValueError('LJ unexpected archive bytes')
    report(stats(record))
