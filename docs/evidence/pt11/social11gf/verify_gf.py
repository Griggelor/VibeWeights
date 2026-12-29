"""Standard library replay. FG truth, realized demand and prior usage are supplied."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random

PIN = '61478c23a1708bbdc1332fe5d44f3d2e0caf494a98ab890425f71348454e6584'
ARMS = ('learned', 'blind', 'greedy', 'local', 'free', 'best', 'conflict', 'cheap')
FIELDS = ('right', 'wrong', 'open', 'paid', 'third', 'own', 'missing', 'delayed', 'gained', 'dropped')


def wire(x):
    return json.dumps(x, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()


def digest(x):
    return sha256(x).hexdigest()


def draw(key, true, frequent, swapped=False):
    rng = Random('gf-open-'+key)
    risk = not rng.randrange(3)
    common = rng.random() < (.21 if risk else .02)
    kin = rng.random() < .18
    seen = []
    for i in range(2):
        missing = rng.random() < .10
        wrong = rng.random() < (.06 if i == swapped else .31)
        seen.append(0 if missing else 1 if bool(true) ^ (common or wrong) else -1)
    removed = kin and all(seen)
    if removed:
        seen[1] = 0
    mode = rng.randrange(4)
    card = (tuple(seen), risk, bool(frequent), rng.choice((1, 2, 4)), (1, 1, 4, 0)[mode], mode == 1)
    replies = [0]
    for i in (1, 2):
        p = Random(f'gf-pay-{key}-{i}')
        absent = p.random() < (.14 if i == 1 else .08)
        threshold = ((.055, .34), (.06, .025))[i-1][int(swapped)]
        flipped = p.random() < threshold
        if common and i == 1 and p.random() < .65:
            flipped = True
        replies.append(0 if absent else 1 if bool(true) ^ flipped else -1)
    return card, replies, int(removed), int(common)


def estimate(rows, blind=False):
    n = Counter()
    for (votes, risk, frequent, *_), a, reply, right, uses in rows:
        k = False if blind else risk
        n[k, votes, right] += 1
        n['u', frequent] += uses
        n['n', frequent] += 1
        n[k, a, right, reply] += 1
        n[k, a, right, 'all'] += 1
        for i, v in enumerate(votes):
            if v:
                n[i, 'seen'] += 1
                n[i, 'ok'] += ((v == 1) == right)
    return n


def value(n, card, action, blind=False):
    pair, risk, frequent, _, _, delay = card
    risk = risk and not blind
    yes, no = [1+n[risk, pair, bit] for bit in (1, 0)]
    initial = yes >= 4*no
    def conditional(reply, right):
        return Fraction(n[risk, action, right, reply]+1, n[risk, action, right, 'all']+3)
    def margin(reply):
        return yes*conditional(reply, 1)-4*no*conditional(reply, 0)
    neg, pos = margin(-1), margin(1)
    # Marginal value is the profit obtained by changing the original release.
    benefit = (max(0, -neg)+max(0, -pos)) if initial else (max(0, neg)+max(0, pos))
    demand = Fraction(n['u', frequent]+6, n['n', frequent]+1)
    if action == 2 and delay:
        demand /= 2
    amount = round(benefit*demand*1000000/(yes+no))-1000000*card[2+action]
    return amount, {0: initial, -1: neg >= 0, 1: pos >= 0}


def optimize(cards, options, greedy, limit):
    if greedy:
        ranked = sorted((Fraction(-v, c[a+2]), i, a) for i, (c, row) in
                        enumerate(zip(cards, options)) for a, v in row if v > 0)
        plan = [0]*len(cards)
        for _, i, a in ranked:
            if not plan[i] and cards[i][2+a] <= limit:
                plan[i] = a
                limit -= cards[i][2+a]
        return plan
    # Carry an encoded action word and backtrack by base three digits.
    options_by_cost = {0: (0, 0)}
    for c, row in zip(cards, options):
        new = {p: (u, code*3) for p, (u, code) in options_by_cost.items()}
        for a, delta in row:
            if delta <= 0:
                continue
            for p, (u, code) in options_by_cost.items():
                target = p+c[a+2]
                if target <= limit and (target not in new or u+delta > new[target][0]):
                    new[target] = u+delta, code*3+a
        options_by_cost = new
    _, _, code = max((u, -p, x) for p, (u, x) in options_by_cost.items())
    return [(code//3**j)%3 for j in reversed(range(len(cards)))]


def simulate(cards, labels, responses, model, arm, details=None, limit=None):
    limit = len(cards) if limit is None else limit
    remaining = limit
    single = max((0, 1), key=lambda i: Fraction(model[i, 'ok'], model[i, 'seen'] or 1))
    fixed, options, releases = [], [], []
    for c in cards:
        costs = (0, c[3], c[4])
        direct = 2 if arm == 'cheap' and 0 < c[4] < c[3] else 1
        if arm not in ('conflict', 'cheap') or set(c[0]) != {-1, 1} or costs[direct] > remaining:
            direct = 0
        remaining -= costs[direct]
        fixed.append(direct)
        available = (1, 2) if c[4] else (1,)
        estimates = {a: value(model, c, a, arm == 'blind') for a in available}
        options.append([(a, v) for a, (v, _) in estimates.items() if arm != 'local' or a == 2])
        releases.append({0: {0: estimates[1][1][0]}, **{a: x[1] for a, x in estimates.items()}})
    plan = fixed if arm in ('conflict', 'cheap', 'free', 'best') else optimize(cards, options, arm == 'greedy', limit)
    replies = [r[a] for r, a in zip(responses, plan)]
    flags = [(s[0][0], s[a][r]) for s, a, r in zip(releases, plan, replies)]
    if arm == 'best':
        flags = [(c[0][single] == 1,)*2 for c in cards]
    return plan, replies, tally(cards, labels, plan, replies, flags, details)


def tally(cards, labels, plan, answers, flags, details=None):
    result = []
    for c, (truth, uses), a, reply, (old, new) in zip(cards, labels, plan, answers, flags, strict=True):
        delay = a == 2 and c[5]
        start = uses//2 if delay else 0
        actual = sum(old if i < start else new for i in range(uses))
        delta = (actual-uses*old)*truth
        row = [actual*truth, actual*(1-truth), uses-actual, (0, c[3], c[4])[a],
               int(a == 1), int(a == 2), int(a != 0 and not reply), int(delay), max(delta, 0), max(-delta, 0)]
        result.append(row)
        if details is not None:
            relation = {0: 'absent', 1: 'agree', -1: 'conflict'}[c[0][0]*c[0][1]]
            cell = details.setdefault(relation+'-'+str(int(c[1])), Counter())
            cell.update(dict(zip(FIELDS, row)))
            cell['cases'] += 1
    return list(map(sum, zip(*result))) if result else [0]*10


def summary(series, arms=ARMS):
    total = {arm: list(map(sum, zip(*(r[arm] for r in series)))) for arm in arms}
    def points(x, p=4):
        return x[0]-p*x[1]-x[3]
    scores = {a: [points(total[a], p) for p in (2, 4, 8)] for a in arms}
    comparisons = {}
    for a in arms[1:]:
        d = [points(r[arms[0]])-points(r[a]) for r in series]
        comparisons[a] = [sum(d), sum(sorted(d)[:-2]), sum(x > 0 for x in d), sum(x < 0 for x in d)]
    return dict(totals=total, net=scores, differences=comparisons,
                passed=all(min(x, y, w-l) > 0 for x, y, w, l in comparisons.values()))


def replay(cases):
    fitting, data, traces, cells = [], [], [], {}
    secondary, shifts = [], []
    for expected, (seed, results, related, common) in zip(range(1000, 1064), cases, strict=True):
        if seed != expected:
            raise ValueError('wrong start')
        cards, replies, removed, shared = zip(*(draw(f'{seed}-{i}', y, f) for i, (y, _, f) in enumerate(results)))
        if (sum(removed), sum(shared)) != (related, common):
            raise ValueError('wrong related count')
        labels = [(bool(y), n) for y, n, _ in results]
        if seed < 1032:
            rng = Random(f'gf-order-{seed}')
            left = len(cards)
            for c, r, (yes, n) in zip(cards, replies, labels):
                a = rng.choice([0]+[j for j in (1, 2) if 0 < c[j+2] <= left])
                left -= (0, c[3], c[4])[a]
                fitting.append((c, a, r[a], yes, n))
            continue
        if seed == 1032:
            normal, blind = estimate(fitting), estimate(fitting, True)
        plans, paid, totals = {}, {}, {}
        for arm in ARMS:
            model = blind if arm == 'blind' else normal
            plans[arm], paid[arm], totals[arm] = simulate(cards, labels, replies, model, arm,
                                                          cells if arm == 'learned' else None)
        traces.append([plans, paid])
        data.append(totals)
        reduced = {}
        for arm in ARMS:
            m = blind if arm == 'blind' else normal
            p, _, reduced[arm] = simulate(cards, labels, replies, m, arm, limit=len(cards)//4)
            if arm == 'learned':
                shifts.append([len(cards)//4, sum(a != b for a, b in zip(p, plans[arm]))])
        secondary.append(reduced)
    return dict(schema='vw-gf-1', published=0, cases=cases, training=fitting,
                fields=FIELDS, series=data, details=cells, trace=digest(wire(traces)), summary=summary(data),
                exploratory=dict(changes=shifts, series=secondary, summary=summary(secondary)))


def verify():
    raw = Path(__file__).with_name('advice11gf.json').read_bytes()
    if digest(raw) != PIN or wire(replay(json.loads(raw)['cases']))+b'\n' != raw:
        raise ValueError('inconsistent GF evidence')
    print('GF agreement on admitted votes, paid plans, observed replies, learned values and scores')


if __name__ == '__main__':
    verify()
