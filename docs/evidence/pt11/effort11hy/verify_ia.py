"""Independent reconstruction from GS offers and executed FT receipts."""
from base64 import b64decode
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from zlib import decompress

FILE = Path(__file__).with_name('ia.json')
ARMS = 'id ih flex reserve half id_own ih_own'.split()
ALL = ARMS + 'id_mean id_withdrawn ih_mean ih_withdrawn'.split()
UNIT = 10**6


def check(ok, label):
    if not ok:
        raise ValueError(f'IA mismatch in {label}')


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def nearest(n, d):
    sign = -1 if n < 0 else 1
    return sign*int(Fraction(abs(n), d)+Fraction(1, 2))


def fit(samples):
    # Solve the regularized normal equations with exact rational arithmetic.
    columns = list(zip(*(list(x)+[100*UNIT*(b-a)] for x, a, b in samples), strict=True))
    matrix = [[Fraction(sum(p*q for p, q in zip(x, y, strict=True)) + (320000 if i == j else 0))
               for j, y in enumerate(columns)] for i, x in enumerate(columns[:12])]
    for k in range(12):
        pivot = matrix[k][k]
        matrix[k] = [v/pivot for v in matrix[k]]
        for j in range(12):
            if j != k:
                matrix[j] = [v-matrix[j][k]*p for v, p in zip(matrix[j], matrix[k], strict=True)]
    return [round(row[-1]) for row in matrix]


def order(rates, opening):
    # Keep all transitions, retaining the first optimum at each total price.
    best = {0: (0, [])}
    for bids in rates:
        paths = {p: [(v, slots+[-1])] for p, (v, slots) in best.items()}
        for p, (v, slots) in best.items():
            for i, (c, y) in enumerate(bids):
                if p+c <= opening and y > 0:
                    paths.setdefault(p+c, []).append((v+y, slots+[i]))
        best = {p: max(options, key=lambda a: a[0]) for p, options in paths.items()}
    return best[max(best, key=lambda p: (best[p][0], -p))][1]


def features(rates, opening):
    f, r = order(rates, opening), order(rates, opening-1)
    cols = [[max([0]+[v for c, v in q if c == price]) for q in rates] for price in (1, 2)]
    chosen = [[(0, 0) if j == -1 else q[j] for q, j in zip(rates, choice, strict=True)] for choice in (f, r)]
    costs = [c for c, v in chosen[0]]
    now, less = (sum(v for c, v in row) for row in chosen)
    return [100, 25*opening-100, 25*costs.count(2), 25*costs.count(1),
            25*sum(i != j for i, j in zip(f, r, strict=True)), 100*int(sum(costs) < opening),
            nearest(now, 40000), nearest(now-less, 10000),
            *(nearest(max(v), 10000) for v in cols), *(nearest(sum(v), 40000) for v in cols)]


def predict(rates, cap, model):
    return nearest(sum(a*b for a, b in zip(features(rates, cap), model, strict=True)), 100)


def demands(n, t):
    sizes = Random(f'hb-demand-{n}').sample([1, 1, 2, 4], 4)
    for k in range(t):
        j = sizes.index(4)
        i = Random(f'hb-shift-{n}-{k}').choice([i for i in range(4) if sizes[i] == 1])
        sizes[i], sizes[j] = 4, 1
    return sizes


def account(record, amount, t, sizes, cache, actions, counter):
    mask, hits = record
    check(type(mask) is int and mask in range(256) and len(hits) == 8
          and all(v in '012345' for v in hits), 'application')
    bits = [(mask >> j) & 1 for j in range(8)]
    actions.append(bits)
    sparse = []
    for n in sizes:
        start = len(sparse)
        check(len(set(bits[start:start+n])) == 1, 'repeated answer')
        sparse.extend([n == 1]*n)
    for j, a in enumerate(bits):
        check(cache.setdefault((j, a), hits[j]) == hits[j], 'same FT application')
    counter.update(paid=amount, right=sum(map(int, hits)),
                   rare=sum(int(v) for v, rare in zip(hits, sparse, strict=True) if rare))
    counter['late' if t % 2 else 'early'] += amount


def group(data, split, g, model, actions, samples, budget_totals):
    check(len(data) == 6, 'periods')
    paired = split in ('train', 'check')
    arms = ARMS[2:4] if paired else ARMS
    group_scores = {a: Counter() for a in (arms if paired else ALL)}
    source = 4*(620+g)
    initial = Random(f'hb-budget-{1612+g}').randrange(2)
    for t, period in enumerate(data):
        early = not t % 2
        if early:
            caps = {'switch': [2, 6], 'scarce': [2, 3]}.get(split, [4, 8])
            cap = caps[(initial+t//2) % 2]
            left = dict.fromkeys(arms, cap)
            counters = {a: Counter() for a in group_scores}
        sizes = [demands(source+j, t) for j in range(4)]
        # Reconstruct the simulator's feedback mask from the independent
        # source and FT streams, without consulting the learner's totals.
        shift = t//2 if split in ('switch', 'scarce') else t//3
        permutation = Random(f'hb-source-{1912+g}').sample(range(4), 4)
        seen = []
        for k, kind in enumerate(permutation):
            seed = 43504+24*g+6*k+t
            threshold = [4, 2, 4, 4][(kind+shift) % 4]
            seen.append([Random(f'hb-use-{seed}-{j}').randrange(5) < threshold for j in range(8)])
        receipts = [{} for j in range(4)]
        charged = {}
        for arm, pupils in zip(arms, period, strict=True):
            check(len(pupils) == 4, 'pupils')
            c = counters[arm]
            catalogs = [p[0] for p in pupils]
            rates = []
            for catalog in catalogs:
                kinds = [tag//4 for tag, _ in catalog]
                check(kinds in ([1, 2], [1, 3, 2], [1, 2, 4], [1, 3, 2, 4]), 'GS menu')
                rates.append([[1 if k in (1, 3) else 2, v]
                              for k, (_, v) in zip(kinds, catalog, strict=True)])
            if paired and early:
                if arm == 'flex':
                    frozen = catalogs
                    x = features(rates, cap)
                else:
                    check(catalogs == frozen, 'common start')
            full = order(rates, left[arm])
            expected = full
            if arm.endswith('_own'):
                check(all(len(q) == 2 for q in rates), 'own proposals')
                expected = [v-1 for v in charged[arm[:2]]]
            elif early and arm in ('id', 'ih'):
                if predict(rates, cap, model) > 0:
                    expected = order(rates, cap-1)
                veto = arm == 'ih' and any(i >= 0 and i != j and sizes[k][catalogs[k][i][0] % 4] == 1
                                           for k, (i, j) in enumerate(zip(full, expected, strict=True)))
                if veto:
                    expected = full
                c.update(changed=int(expected != full), veto=int(veto))
            elif early and arm in ('half', 'reserve'):
                expected = order(rates, cap//2 if arm == 'half' else cap-1)
            check(expected == [r[1] for r in pupils], 'allocation')
            charged[arm] = []
            for k, (catalog, slot, imported, visible, raw, *views) in enumerate(pupils):
                kind, index = divmod(catalog[slot][0], 4) if slot >= 0 else (0, 0)
                check(imported in (0, 1) and (kind == 4 or imported == (kind == 3)), 'import')
                cost = [0, 1, 2, 1, 2][kind]
                charged[arm].append(cost)
                left[arm] -= cost
                feedback = sum(int(v) for show, v in zip(seen[k], raw[1], strict=True) if show)
                check(left[arm] >= 0 and type(visible) is int and visible == feedback, 'budget or feedback')
                c.update(imports=imported, rare_buys=int(kind > 0 and sizes[k][index] == 1))
                c['feedback_early' if early else 'feedback_late'] += visible
                account(raw, cost, t, sizes[k], receipts[k], actions, c)
                suffixes = ['_mean', '_withdrawn'] if arm in ('id', 'ih') else []
                for suffix, view in zip(suffixes, views, strict=True):
                    account(view, cost, t, sizes[k], receipts[k], actions, counters[arm+suffix])
        if not early:
            if paired:
                samples.append([x]+[c['feedback_early']+c['feedback_late'] for c in counters.values()])
            for arm, c in counters.items():
                group_scores[arm].update(c)
                if not paired:
                    budget_totals.setdefault(str(cap), {a: Counter() for a in ALL})[arm].update(c)
    return group_scores


def differences(groups, candidate, base):
    d = sorted(g[candidate]['right']-g[base]['right'] for g in groups)
    return dict(net=sum(d), trimmed=sum(d)-sum(d[-2:]), wins=sum(v > 0 for v in d),
                losses=sum(v < 0 for v in d), rare=sum(g[candidate]['rare']-g[base]['rare'] for g in groups))


def verify(doc):
    check(doc['schema'] == 'vw-displace-1' and doc['published'] == 0 and doc['development'] is False
          and doc['arms'] == ARMS, 'schema')
    actions, results, passed = [], {}, {}
    for split, start, n in [('train', 0, 60), ('check', 60, 16), ('exam', 76, 16),
                            ('scarce', 92, 16), ('switch', 108, 16)]:
        raw = json.loads(decompress(b64decode(doc['traces'][split], validate=True)))
        check(len(raw) == n, 'cohort')
        samples, by_cap = [], {}
        groups = [group(data, split, start+i, doc['model'], actions, samples, by_cap)
                  for i, data in enumerate(raw)]
        totals = {a: Counter() for a in groups[0]}
        for scores in groups:
            for a, counts in scores.items():
                totals[a].update(counts)
        if split == 'train':
            check(encode(fit(samples)) == encode(doc['model']), 'coefficients')
            mean = nearest(UNIT*sum(b-a for _, a, b in samples), len(samples))
            results[split] = totals
        elif split == 'check':
            errors = Counter()
            for x, a, b in samples:
                estimate = nearest(sum(v*y for v, y in zip(doc['model'], x, strict=True)), 100)
                for name, value in zip(['average', 'learned', 'zero'], [mean, estimate, 0], strict=True):
                    errors[name] += (value-UNIT*(b-a))**2
            passed['ia'] = errors['zero'] > errors['learned'] < errors['average']
            results['calibration'] = dict(pairs=n*3, mean=mean, sse=errors, passed=passed['ia'])
            results[split] = totals
        else:
            protection = differences(groups, 'ih', 'id')
            ok = {'ih': protection['rare'] > 0 and protection['net'] >= 0, 'id': True}
            comparisons = {}
            for a in ('id', 'ih'):
                comparisons[a] = {}
                for b in ('flex', 'reserve', 'half', a+'_own', a+'_mean'):
                    d = differences(groups, a, b)
                    comparisons[a][b] = d
                    if d['net'] <= 0 or d['rare'] < 0 or d['wins'] <= d['losses']:
                        ok[a] = False
                if comparisons[a]['flex']['trimmed'] <= 0 or totals[a]['paid'] > totals['flex']['paid']:
                    ok[a] = False
            results[split] = dict(totals=totals, by_cap=by_cap, differences=comparisons, protection=protection, passed=ok)
            if split == 'exam':
                passed.update(ok)
            else:
                passed['il'] = passed.get('il', True) and all(ok.values())
    check(encode(results) == encode(doc['results']), 'scores')
    check(encode(passed) == encode(doc['passed']), 'conclusions')
    check(len(actions) == doc['heads'] and sha256(encode(actions)).hexdigest() == doc['isolated'], 'heads')
    return len(actions)


if __name__ == '__main__':
    print('IA', verify(json.loads(FILE.read_bytes())), 'heads verified')
