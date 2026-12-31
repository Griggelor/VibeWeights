"""Reconstruct IW from seeds and the archived GG2/GS models, without project imports."""
from base64 import b64decode
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from random import Random
import runpy
import sys
from zlib import decompress

HERE = Path(__file__).resolve().parent
hw = runpy.run_path(str(HERE.parent/'choice11ht/verify_hw.py'))
ia = runpy.run_path(str(HERE.parent/'effort11hy/verify_ia.py'))
raw, digest, nearest = hw['raw'], hw['digest'], ia['nearest']
UNIT = 10**6


def check(ok, label):
    if not ok:
        raise ValueError('IW mismatch in '+label)


def unpack(blob):
    return json.loads(decompress(b64decode(blob, validate=True)))


def intro(g):
    rows = []
    for k in range(4):
        n, s = 8032+4*g+k, 62000+24*g+6*k
        words = Random(f'gk-gap-{s}').sample(hw['WORDS'], 4)[1:]*2
        rows.append([n, s, [hw['lesson'](s, w, j//3, hw['need'](s, w)) for j, w in enumerate(words)]])
    return rows


def caps(g):
    start = Random(f'hb-budget-{3100+g}').randrange(2)
    high = 6 if g in (*range(32, 64), *range(76, 88), *range(104, 120), 201, 203, 205) else 3
    return [[2, high][(start+i) % 2] for i in range(3)]


def offers(initial, pupils, t, own=False):
    menus, states = [], []
    for (n, root, _), (history, _) in zip(initial, pupils, strict=True):
        menu, state = hw['terms'](n, root, t, history)
        if own:
            _, demand, _, local, counts, _ = state
            x = [[100, 100*int(not counts[j]), 100*int(not v), nearest(abs(v), 10000),
                  0, 0, 0, 100, 0, 0, 0, 0] for j, v in enumerate(local)]
            def bid(kind, k, j):
                return demand[j]*nearest(hw['dot'](x[j], hw['GS'][kind]), 100), k, k, j
            menu = [max((bid(kind, k, j) for j in range(4)), key=lambda a: a[0])
                    for k, kind in enumerate(('one', 'teach'), 1)]+[(0, 0, 0, -1)]
            state = (3, demand, [0]*4, local, counts, x)
        menus.append(menu)
        states.append(state)
    rates = [[(cost, v) for v, cost, kind, _ in menu if kind] for menu in menus]
    return menus, states, rates


def application(values, root, t, world, demand, donor):
    hits, bits, seen = [], 0, []
    for i, word in enumerate(hw['WORDS']):
        action = int(values[i] < 0)
        vote = int(donor[i] < 0) if world != 3 else None
        for v in range(demand[i]):
            j = len(hits)
            bits |= action << j
            rng = Random(f'hb-use-{root+t}-{j}')
            seen.append(rng.randrange(5) < (2 if world == 1 else 4))
            ok = [rng.randrange(5) < ((2 if world == 2 else 4) if k == vote else 3) for k in range(2)]
            sizes, _, _ = hw['scene'](root+t, word, v, hw['need'](root, word), True)
            hits.append(sizes[action] if ok[action] else 0)
    return [bits, ''.join(map(str, hits))], sum(v for v, show in zip(hits, seen, strict=True) if show)


def replay(g, data, model, actions, samples, buckets):
    paired = model is None
    arms = ['flex', 'reserve'] if paired else ia['ARMS']
    all_arms = arms if paired else ia['ALL']
    totals = {a: Counter() for a in all_arms}
    initial = intro(g)
    learners = {a: [(deepcopy(h), [None, None]) for _, _, h in initial] for a in arms}
    for t, period in zip(range(6), data, strict=True):
        if not t % 2:
            cap = caps(g)[t//2]
            left = dict.fromkeys(arms, cap)
            counters = {a: Counter() for a in all_arms}
        cache, paid = [{} for _ in range(4)], {}
        for arm, recorded in zip(arms, period, strict=True):
            c, pupils = counters[arm], learners[arm]
            own = arm.endswith('_own')
            menus, states, rates = offers(initial, pupils, t, own)
            full = slots = ia['order'](rates, left[arm])
            if own:
                slots = [cost-1 for cost in paid[arm[:2]]]
            elif not t % 2:
                if paired and arm == 'flex':
                    x = ia['features'](rates, cap)
                if arm in ('id', 'ih'):
                    if ia['predict'](rates, cap, model) > 0:
                        slots = ia['order'](rates, cap-1)
                    veto = arm == 'ih' and any(i >= 0 and i != j and states[k][1][menus[k][i][3]] == 1
                                               for k, (i, j) in enumerate(zip(full, slots, strict=True)))
                    if veto:
                        slots = full
                    c.update(veto=int(veto), changed=int(slots != full))
                elif arm != 'flex':
                    slots = ia['order'](rates, cap//2 if arm == 'half' else cap-1)
            paid[arm] = []
            for k, (slot, row) in enumerate(zip(slots, recorded, strict=True)):
                n, root, _ = initial[k]
                menu = menus[k]
                r = hw['settle'](root, t, states[k], slot, menu[slot], *pupils[k])
                # Even in the personal control the underlying application world
                # is unchanged. Only its classroom lacks donor bids.
                world, demand, donor = hw['terms'](n, root, t, [])[1][:3] if own else states[k][:3]
                kind, index, cost, imported = r['charge']
                paid[arm].append(cost)
                left[arm] -= cost
                check(left[arm] >= 0, 'budget')
                bids = [[4*b+i, v] for v, _, b, i in menu if b]
                record, visible = application(r['active'], root, t, world, demand, donor)
                expected = [bids, slot, int(imported >= 0), visible, record]
                c.update(imports=int(imported >= 0), rare_buys=int(kind > 0 and demand[index] == 1))
                c['feedback_late' if t % 2 else 'feedback_early'] += visible
                ia['account'](record, cost, t, demand, cache[k], actions, c)
                if arm in ('id', 'ih'):
                    mean = [nearest(a+b, 2) for a, b in zip(r['active'], r['local'], strict=True)]
                    for suffix, values in (('_mean', mean), ('_withdrawn', r['local'])):
                        view, _ = application(values, root, t, world, demand, donor)
                        expected.append(view)
                        ia['account'](view, cost, t, demand, cache[k], actions, counters[arm+suffix])
                check(raw(row) == raw(expected), f'FT group {g}, t={t}, {arm}, pupil {k}')
        if t % 2:
            if paired:
                samples.append([x]+[c['feedback_early']+c['feedback_late'] for c in counters.values()])
                keep = Random(f'ia-next-{initial[0][1]}-{t-1}').choice(arms)
                learners = {arm: deepcopy(learners[keep]) for arm in arms}
            for a, c in counters.items():
                totals[a].update(c)
                buckets.setdefault(str(cap), {b: Counter() for b in all_arms})[a].update(c)
    return totals


def estimate(x, model):
    return nearest(hw['dot'](x, model), 100) if model else 0


def online(g):
    initial = intro(g)
    contract = dict(arm='paired', caps=caps(g), hosts=hw['HOSTS'], policy=digest(raw([hw['HEAD'], hw['GS']])),
                    roster=[r[:2] for r in initial], schema='vw-online-iw-1')
    tip = digest(raw(contract)+b'\n'+raw(initial))
    pupils = [(deepcopy(h), [None, None]) for _, _, h in initial]
    control = deepcopy(pupils)
    samples, model, first, rows, baseline = [], [], [], [], []

    def pay(students, opening, reserve):
        menus, states, rates = offers(initial, students, t)
        flex = ia['order'](rates, opening)
        slots = ia['order'](rates, opening-int(reserve))
        receipts = [hw['settle'](initial[j][1], t, states[j], i, menus[j][i], *students[j])
                    for j, i in enumerate(slots)]
        left = opening-sum(r['charge'][2] for r in receipts)
        return dict(opening=opening, left=left, flex=flex, receipts=receipts)

    for t in range(6):
        if not t % 2:
            openings = [caps(g)[t//2]]*2
            balance = openings[0]
            x = ia['features'](offers(initial, pupils, t)[2], balance)
            choice = dict(x=x, predicted=estimate(x, model), frozen=estimate(x, first))
            students = [deepcopy(pupils), deepcopy(pupils)]
            totals = [0, 0]
        arms = [pay(students[k], openings[k], k == 1 and not t % 2) for k in range(2)]
        openings = [a['left'] for a in arms]
        for i, batch in enumerate(arms):
            totals[i] += sum(sum(r['counts']) for r in batch['receipts'])
        if t % 2:
            pupils = students[int(choice['predicted'] > 0)]
            if x[4]:
                samples.append([x, *totals])
                model = ia['fit'](samples)
                if not first:
                    first = model
        row = dict(t=t, arms=arms, choice=choice, model=model)
        tip = digest(tip.encode()+raw(row))
        rows.append(row)
        reference = pay(control, balance, False)
        del reference['flex']
        balance = reference['left']
        baseline.append(dict(reference, t=t))
    return dict(g=g, stop=g % 4+1, exits=[71, 72, 0], tip=tip, rows=rows, flex=baseline)


def online_scores(groups):
    counts = {}
    rows = [r for g in groups for r in g['rows']]
    for name in ('main', 'probe', 'flex'):
        receipts = ([r for g in groups for p in g['flex'] for r in p['receipts']] if name == 'flex' else
                    [r for p in rows for r in p['arms'][int((p['choice']['predicted'] > 0) == (name == 'main'))]['receipts']])
        counts[name] = dict(paid=sum(r['charge'][2] for r in receipts), decisions=len(receipts),
                            visible=sum(sum(r['counts']) for r in receipts), right=sum(r['right'] for r in receipts))
    choices = [p['choice'] for p in rows[::2] if p['choice']['x'][4]]
    changes = sum(a['model'] != b['model'] for a, b in zip(rows[::2], rows[1::2], strict=True))
    transitions = dict(displaced=len(choices), reserve=sum(c['predicted'] > 0 for c in choices),
                       vs_first=sum((c['predicted'] > 0) != (c['frozen'] > 0) for c in choices))
    if changes:
        transitions.update(model=changes)
    return dict(counts=counts, transitions=transitions)


def calibration(train, test, models):
    mean = nearest(UNIT*sum(b-a for _, a, b in train), len(train))
    def error(rows):
        estimates = dict(zero=lambda x: 0, average=lambda x: mean, all=lambda x: estimate(x, models[1]),
                         learned=lambda x: estimate(x, models[0]))
        sse = {k: sum((f(x)-UNIT*(b-a))**2 for x, a, b in rows) for k, f in estimates.items()} if rows else {}
        return dict(n=len(rows), sse=sse)
    total = error(test)
    by_cap = {str(c): error([r for r in test if 4+r[0][1]//25 == c]) for c in (2, 3, 6)}
    errors = total['sse']
    ok = bool(test) and errors['learned'] < min(errors['zero'], errors['average'], errors['all'])
    return dict(total, by_cap=by_cap, passed=ok, mean=mean)


def evaluate(groups, totals, buckets):
    protection = ia['differences'](groups, 'ih', 'id')
    passed, differences = {}, {}
    for a in ('id', 'ih'):
        d = {b: ia['differences'](groups, a, b) for b in ('flex', 'reserve', 'half', a+'_own', a+'_mean')}
        differences[a] = d
        passed[a] = (d['flex']['trimmed'] > 0 and totals[a]['paid'] <= totals['flex']['paid']
                     and all(v['net'] > 0 and v['rare'] >= 0 and v['wins'] > v['losses'] for v in d.values()))
    passed['ih'] &= protection['net'] >= 0 and protection['rare'] > 0
    return dict(totals=totals, by_cap=buckets, differences=differences, protection=protection, passed=passed)


def verify(doc):
    check(doc['schema'] == 'vw-scarce-iw-1' and type(doc['published']) is int and not doc['published'], 'schema')
    groups = [online(g) for g in range(120, 124)]
    check(raw(groups) == raw(unpack(doc['resumes'])), 'restart')
    check(raw(online_scores(groups)) == raw(doc['online']), 'online')
    actions, results = [], {}
    for split, start, end in (('train', 0, 64), ('check', 64, 88), ('scarce', 88, 104), ('switch', 104, 120)):
        samples, buckets = [], {}
        model = None if start < 88 else models[0]
        data = unpack(doc['traces'][split])
        scores = [replay(g, trace, model, actions, samples, buckets)
                  for g, trace in zip(range(start, end), data, strict=True)]
        totals = {a: Counter() for a in scores[0]}
        for score in scores:
            for a, v in score.items():
                totals[a].update(v)
        if model is not None:
            results[split] = evaluate(scores, totals, buckets)
            continue
        selected = [(x, f, r) for x, f, r in samples if x[4] > 0]
        check(all(f == r for x, f, r in samples if not x[4]), 'null action')
        results[split] = dict(totals=totals, pairs=len(samples), changed=len(selected),
                              positive=sum(f < r for _, f, r in selected), negative=sum(f > r for _, f, r in selected))
        if split == 'train':
            train = selected
            models = [ia['fit'](selected), ia['fit'](samples)]
            check(raw(models) == raw([doc['model'], doc['all_model']]), 'coefficients')
        else:
            results['calibration'] = calibration(train, selected, models)
    check(raw(results) == raw(doc['results']), 'scores')
    check(len(actions) == doc['heads'] and digest(raw(actions)) == doc['isolated'], 'isolated')
    return len(actions)


def extra_group(g):
    group = online(g)
    initial = intro(g)
    history = [(deepcopy(h), [None, None]) for _, _, h in initial]
    double = []
    for t in range(6):
        opening = left if t % 2 else caps(g)[t//2]*2
        menus, states, rates = offers(initial, history, t)
        slots = ia['order'](rates, opening)
        receipts = [hw['settle'](initial[j][1], t, states[j], i, menus[j][i], *history[j])
                    for j, i in enumerate(slots)]
        left = opening-sum(r['charge'][2] for r in receipts)
        double.append(dict(t=t, opening=opening, left=left, receipts=receipts))
    return dict(g=g, rows=group['rows'], flex=group['flex'], double=double)


def followup(doc):
    records = []
    for filename, count in ((HERE.parent/'effort11hy/ia.json', 60), (HERE/'iw.json', 64)):
        archive = json.loads(filename.read_bytes())
        training = unpack(archive['traces']['train'])
        for g, trace in zip(range(count), training, strict=True):
            if count == 60:
                ia['group'](trace, 'train', g, None, [], records, {})
            else:
                replay(g, trace, None, [], records, {})
    filtered = [s for s in records if s[0][4] != 0]
    models = [ia['fit'](rows) for rows in (filtered, records)]
    groups = [extra_group(g) for g in range(124, 136)]
    check(raw(groups) == raw(unpack(doc['groups'])), 'extra receipts')
    samples = []
    for group in groups:
        rows = group['rows']
        for t in (0, 2, 4):
            x = rows[t]['choice']['x']
            if x[4]:
                scores = [sum(sum(r['counts']) for p in rows[t:t+2] for r in p['arms'][i]['receipts'])
                          for i in range(2)]
                samples.append([x, *scores])
    online_summary = online_scores(groups)
    counts = online_summary['counts']
    receipts = [r for g in groups for b in g['double'] for r in b['receipts']]
    counts['double'] = dict(decisions=len(receipts), paid=sum(r['charge'][2] for r in receipts),
                            right=sum(r['right'] for r in receipts), visible=sum(sum(r['counts']) for r in receipts))
    paid = sum(counts[k]['paid'] for k in ('main', 'probe'))
    passed, differences = paid <= counts['double']['paid'], {}
    for key in ('flex', 'double'):
        diffs = [online_scores([g])['counts']['main']['right']-sum(r['right'] for p in g[key] for r in p['receipts'])
                 for g in groups]
        wins, losses = sum(d > 0 for d in diffs), sum(d < 0 for d in diffs)
        trimmed = sum(diffs)-sum(sorted(diffs)[-2:])
        passed &= wins > losses and trimmed > 0 and sum(diffs) > 0
        differences[key] = dict(net=sum(diffs), wins=wins, losses=losses, trimmed=trimmed)
    expected = dict(schema='vw-scarce-iw-extra-1', published=0, groups=doc['groups'],
                    model=models[0], all_model=models[1], pairs=len(records), changed=len(filtered),
                    calibration=calibration(filtered, samples, models), online=online_summary,
                    differences=differences, paid=paid, passed=passed)
    check(raw(doc) == raw(expected), 'follow-up')
    return len(samples)


if __name__ == '__main__':
    if sys.argv[1:] == ['--followup']:
        print('IW', followup(json.loads((HERE/'iw_extra.json').read_bytes())), 'extra contrasts verified')
    elif len(sys.argv) == 1:
        print('IW', verify(json.loads((HERE/'iw.json').read_bytes())), 'heads verified')
    else:
        raise SystemExit('unexpected arguments')
