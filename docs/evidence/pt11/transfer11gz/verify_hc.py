"""Standard library replay. No learner, experiment or SQL imports."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
gx = runpy.run_path(str(HERE.parent/'selection11gp/verify_gx.py'))
gv, gr, gf = gx['gv'], gx['gr'], gx['gf']
wire, digest, stamp = gx['wire'], gx['digest'], gx['stamp']
ARMS = 'hc balanced skip prior local free hg short unseen penalty hk flex share'.split()
BASE = {'hc': 'skip', 'hg': 'hc', 'hk': 'hg'}
CONTROL = {'hc': 'balanced skip prior local free', 'hg': 'hc short unseen penalty prior',
           'hk': 'hg flex share'}


def sample(seed, t, shifted):
    dice = Random('hc-sample-%d-%d' % (seed, t))
    tags = sorted([2, *([1]*3), *([0]*8)])
    dice.shuffle(tags)
    offers, replies, actual, reports = [], [], [], []
    for i, g in enumerate(tags):
        good = dice.random() < .84
        flag = dice.randrange(2)
        n = dice.randrange(7)+6*(flag ^ shifted)
        reported = dice.random() < (.15 if shifted else .875)
        name = f'hc-{seed}-{t}-{i}'
        offer, r, *_ = gf['draw'](name, good, flag, shifted)
        supplier = Random('gv-third-'+name)
        unavailable, error = supplier.random() < .10, supplier.random() < .04
        r[1] = 0 if unavailable else 1 if good ^ error ^ (g == 2 and shifted) else -1
        offers.append(offer)
        replies.append(r)
        actual.append((good, n))
        reports.append((good if reported else None, n))
    return tags, offers, replies, actual, reports


def condition(memory, history, arm):
    n, chosen = memory.current()
    if arm not in ARMS[6:]:
        return n, chosen
    signs = []
    for period in (history[-4:] if arm == 'short' else history):
        for _, act, vote, label, _ in period:
            if act == 1:
                if not vote:
                    signs.append(0)
                elif label is not None or arm == 'penalty':
                    signs.append(1 if label == (vote == 1) else -1)
    if arm != 'short':
        signs = signs[-8:]
    n = n.copy()
    for context in range(2):
        for y in range(2):
            votes = Counter((2*y-1)*x for x in signs+[1]*3)
            for value in (1, 0, -1):
                n[context, 1, y, value] = votes[value]
            n[context, 1, y, 'all'] = sum(votes.values())
    return n, chosen


def market(arm, groups, cards, used, models, prior, history, limit, keep):
    slot = None
    if arm == 'balanced':
        eligible = [i for i, k in enumerate(groups) if used[k] < 8]
        if eligible:
            slot = min(eligible, key=lambda i: (used[groups[i]], groups[i], cards[i][3]))
    rates, probes, rows = [], set(), []
    for i, (k, c) in enumerate(zip(groups, cards)):
        row = []
        if i != slot and arm != 'free':
            for a in (1, 2):
                cost = c[2+a]
                if not cost or (arm == 'local' and a == 1):
                    continue
                v = gf['value'](models[k], c, a)[0]
                if a == 1 and arm not in ('balanced', 'prior') and not (k == 2 and arm == 'skip'):
                    available = [y is not None for t in history[k][-4:] for _, _, _, y, _ in t]
                    p = (7+sum(available))*1000//(8+len(available)) if arm != 'unseen' else 1000
                    extra = (gf['value'](prior, c, 1)[0]+1000000*cost)*p//(500*(1+used[k]))
                    if v <= 0 < v+extra:
                        probes.add(i)
                    v += extra
                row.append((a, v))
        if row:
            rate, width = max((u//c[j+2], c[j+2]) for j, u in row)
            rates.extend([rate]*width)
        rows.append([(j, u-keep*c[j+2]) for j, u in row])
    plan = gf['optimize'](cards, rows, False, limit-(0 if slot is None else cards[slot][3]))
    if slot is not None:
        plan[slot] = 1
        probes.add(slot)
    track = arm not in ('balanced', 'prior', 'local', 'free')
    return plan, sorted(i for i in probes if plan[i] == 1), sorted([0]*4+rates)[-4] if track else 0


def replay(seed, change, prior, blank):
    b = seed-292
    rng = Random(f'hk-budget-{b}')
    first = rng.randint(4, 7)
    last = first+rng.randint(8, 11)
    totals = [{a: [0]*14 for a in ARMS} for _ in range(3)]
    budgets = {}
    traces = [{} for _ in range(24)]
    outcomes = [sample(seed, t, change and first <= t < last) for t in range(24)]
    for a in ARMS:
        members = [gr['Memory'](prior if a == 'prior' else blank, a) for _ in range(3)]
        settled = [[], [], []]
        used, open_ = Counter(), []
        costs, rates, thresholds = [], [], []
        for t, (groups, cards, replies, truth, reports) in enumerate(outcomes):
            if t >= 2:
                for k, (choice, candidates, rows) in enumerate(open_[t-2]):
                    members[k].close(choice, candidates, rows)
                    settled[k].append(rows)
            models, choices = zip(*(condition(m, h, a) for m, h in zip(members, settled)))
            left = 12-sum(costs[t-t%3:])
            limit = left if a in ('flex', 'hk') else left//(3-t%3) if a == 'share' else 4
            keep = 0
            if a == 'hk' and t and t%3 < 2:
                past = rates[-6:]
                keep = sum(past)*(8-4*(t%3))//(len(past)*max(left, 1))
            plan, probes, rate = market(a, groups, cards, used, models, prior, settled, limit, keep)
            paid = [r[j] for j, r in zip(plan, replies)]
            each = [(c, j, v, *o) for c, j, v, o in zip(cards, plan, paid, reports)]
            flags = [gr['signals'](models[g], [c], [j], [v])[0]
                     for g, (c, j, v, *_) in zip(groups, each)]
            amount = sum(c[j+2] for c, j in zip(cards, plan) if j)
            if amount > limit:
                raise ValueError('overspent')
            used.update(g for g, j in zip(groups, plan) if j == 1)
            costs.append(amount)
            rates.append(rate)
            thresholds.append(keep)
            traces[t][a] = plan, probes, paid, flags, choices, limit, keep, rate, amount
            open_.append([(choices[k], m.candidates(), [r for g, r in zip(groups, each) if g == k])
                          for k, m in enumerate(members)])
        budgets[a] = [sum(costs), sum(max(0, v-4) for v in costs),
                      sum(v > 0 for v in thresholds), 96-sum(costs)]
    for (groups, cards, _, truth, _), trace in zip(outcomes, traces):
        hits = {a: gr['answers'](cards, truth, r[0], r[3]) for a, r in trace.items()}
        for k, block in enumerate(totals):
            def local(xs):
                return [x for x, g in zip(xs, groups) if g == k]
            def size(valid):
                return sum(groups[i] == k for i, _ in valid)
            for a, (plan, probes, paid, flags, *_) in trace.items():
                vals = gf['tally'](*map(local, (cards, truth, plan, paid, flags)))
                base = hits[BASE.get(a, 'prior')]
                extra = [cards[i][3] for i in probes if groups[i] == k]
                vals += [len(extra), sum(extra), size(hits[a]-base), size(base-hits[a])]
                block[a] = [x+y for x, y in zip(block[a], vals)]
    return [seed, b, first, last, totals, budgets, stamp(traces)]


def experiment(seeds):
    prior, blank = gr['initial'](), gv['neutral']()
    reports = {}
    for view in ('stable', 'change'):
        rows = [replay(s, view == 'change', prior, blank) for s in seeds]
        sums = [{a: [sum(r[4][g][a][i] for g in range(3)) for i in range(14)]
                 for a in ARMS} for r in rows]
        summaries, passes = {}, {}
        for arm, controls in CONTROL.items():
            summary = summaries[arm] = gf['summary'](sums, [arm]+controls.split())
            def net(a):
                return sum(r[4][2][a][0]-4*r[4][2][a][1]-r[4][2][a][3] for r in rows)
            summary['rare_margin'] = net(arm)-net(BASE[arm])
            passes[arm] = summary['passed'] and net(arm) >= net(BASE[arm])
        reports[view] = dict(rows=rows, summaries=summaries, passed=passes)
    return dict(schema='vw-hc-1', published=0, calibration=gf['PIN'], reports=reports,
                anchors=BASE, fields=gf['FIELDS']+('probes','probe_cost','new_vs_anchor','lost_vs_anchor'),
                accounts=['paid','over_four','priced','expired'])


def journal(seed, rows, bases, rules):
    if (len(bases) != 2 or bases[0]['case'][:2] == bases[1]['case'][:2]
            or bases[0]['parent'] != bases[1]['parent'] or any(b['events'] for b in bases)):
        raise ValueError('bad GI base')
    root = authority = stamp(['gi-1', list(map(stamp, bases)), rules])
    state = stamp(['ho-1', root, rows])
    owners, generation = ['first', 'first'], [0, 0]
    source = json.loads(wire(bases))
    events, denied, paid, rights = [], [], [], []
    held, crashed = None, None
    earned, retired = 0, 0
    points = [0, 0]

    def token(k):
        return stamp([root, k, owners[k], generation[k], stamp(source[k]), 0, rules[0]])

    def snap():
        return [state, authority, len(paid), sum(paid), earned, retired, points.copy(),
                stamp([held, list(enumerate(rights))[earned+retired:]])]

    def reject(name, kind, payload):
        denied.append([len(events), name, stamp([state, kind, payload])])

    def record(kind, payload):
        nonlocal state
        state = stamp([state, kind, payload])
        events.append([kind, payload, snap()])

    def close(j):
        nonlocal earned, retired
        key, _, _, truth, k, item = rows[j]
        actual = truth if rights[j] == token(k) else None
        row = [key, item, rights[j], actual]
        if actual is None or j == 0:
            reject('wrong-result', 'result', row[:3]+[truth if actual is None else (truth+1)%41])
        if actual is None:
            retired += 1
        else:
            earned += 1
            points[k] += truth
        record('result', row)

    switches = {2: [(26, 'second'), (27, None), (28, 'first')], 4: [(32, 'second')]}
    swapped = False
    for i, (name, bought, fee, value, k, item) in enumerate(rows):
        held = [name, item, k, token(k), fee]
        record('reserve', held)
        if seed == 1316 and i in switches:
            cancelled, held = held, None
            for clock, owner in switches[i]:
                update = ['transfer' if owner else 'revoke', 0, token(0), clock,
                          owner or 'second', 'lesson'+str(clock), None]
                authority = stamp([authority, update])
                owners[0] = owner
                generation[0] += 1
                source[0]['closed'] = clock
                points[0] = 0
                record('authority', update)
                if owner is None:
                    reject('revoked', 'reserve', cancelled)
            reject('retired', 'pay', cancelled)
            held = [name, item, k, token(k), fee]
            record('reserve', held)
        if i == 0:
            reject('premature', 'result', [name, item, token(k), value])
            denied.append([len(events), 'old-revision', state])
        same = [r[5] for r in rows if r[5] != item and r[2] == fee]
        if not swapped and fee and same:
            reject('same-price', 'pay', [name, same[0], k, token(k), fee])
            swapped = True
        old = snap()
        entry, held = held, None
        paid.append(fee)
        rights.append(token(k))
        if fee and i >= 2 and crashed is None:
            expected = stamp([state, 'pay', entry])
            denied.append([len(events), 'committed', expected])
            record('pay', entry)
            crashed = [len(events)-1, expected, old, snap()]
        else:
            record('pay', entry)
        if i == 0:
            reject('duplicate', 'pay', entry)
        if i >= 2:
            close(i-2)
    close(len(rows)-2)
    close(len(rows)-1)
    if not swapped or not crashed or retired != (2 if seed == 1316 else 0):
        raise ValueError('missing probe or incorrect expiration')
    return dict(seed=seed, bases=bases, log=events, denied=denied, interruption=crashed)


def recover(received):
    raw = (HERE/'classroom11hb.json').read_bytes()
    if digest(raw) != '999b846da6bb84fdd132c962fe3418a032e56f0ba15d0fac4e90752d2a4e2f20':
        raise ValueError('unrecognized HB archive')
    samples = json.loads((HERE.parent/'social11gf/advice11gf.json').read_bytes())['training']
    rules = [gx['gi']['fit'](samples[:32]), gx['gi']['fit'](samples)]
    all_rows = []
    for split, group, period, cap, desks in json.loads(raw)['rows']:
        for j, desk in enumerate(desks):
            service = desk[-1][0]
            key = f'hb-{split}-{group}-{period}-{j}'
            fee = [0,1,2,1,2][service[0]]
            score = sum(int(desk[6][service[4] >> b & 1][b]) for b in range(8))
            all_rows.append((key, bool(fee), fee, score, j%2, stamp([desk[0], service[:5]])))
    local = [(f'lesson-{i}', bool(p), p, i+3, i%2, f'activity-{i}')
             for i, p in enumerate([2,0,1,2,1,0,2,1])]
    series = [journal(1316+i, rows, received[i]['bases'], rules)
              for i, rows in enumerate([local, all_rows[:24], all_rows[576:600]])]
    return dict(source=digest(raw), records=stamp(all_rows), count=1152,
                bought=sum(r[1] for r in all_rows), spent=sum(r[2] for r in all_rows),
                score=sum(r[3] for r in all_rows), series=series)


def verify():
    raw = (HERE/'continuity11hc.json').read_bytes()
    if digest(raw) != '98c9c85f51c6e0108e455a20f62ab87ba3469f656719be743c429678a330a45b':
        raise ValueError('unrecognized HC evidence')
    recovered = recover(json.loads(raw)['recovery']['series'])
    if wire(recovered) != wire(json.loads(raw)['recovery']):
        raise ValueError('inconsistent HO/HS charges, permissions or results')
    if wire(dict(**experiment(range(1292,1316)), recovery=recovered))+b'\n' != raw:
        raise ValueError('inconsistent HC/HG/HK choices, accounts or outcomes')
    print('HC HG HK 179712 decisions, HO HS 174 publications and 1152 HB receipts matched')


if __name__ == '__main__':
    verify()
