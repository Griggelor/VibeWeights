"""Reconstruct choices independently using the earlier standalone GF and GR arithmetic."""
from collections import Counter
from pathlib import Path
from random import Random
import runpy

gr = runpy.run_path(str(Path(__file__).with_name('verify_gr.py')))
gf = gr['gf']
wire, digest = gf['wire'], gf['digest']
PIN = 'eccaf388a7d97f4e8544d476d317390db64044d6ebba9454e5c740028733f558'
ARMS = ('balanced', 'no_rare', 'random', 'cheap', 'unprobed', 'prior', 'pooled',
        'cumulative', 'local', 'free')


def neutral():
    prior = gr['initial']()
    return Counter({k: n for k, n in prior.items() if not (len(k) == 4 and k[1] == 1)})


def options(labels, cards, used, models, arm, lottery):
    # Independent exhaustive enumeration of possible reserved slots.
    eligible = [i for i, g in enumerate(labels) if used[g] < 8 and
                (arm != 'no_rare' or g != 2)]
    index = None
    if eligible and arm not in ('prior', 'unprobed', 'free', 'local'):
        if arm == 'cheap':
            index = min(eligible, key=lambda i: cards[i][3])
        else:
            choices = sorted({labels[i] for i in eligible})
            tag = (Random(lottery).choice(choices) if arm == 'random'
                   else min(choices, key=lambda k: used[k]))
            index = min((i for i in eligible if labels[i] == tag), key=lambda i: cards[i][3])
    alternatives, predictions = [], []
    for i, (k, c) in enumerate(zip(labels, cards)):
        scores = {a: gf['value'](models[k], c, a) for a in (1, 2) if c[2+a]}
        predictions.append({0: {0: scores[1][1][0]}, **{a: r[1] for a, r in scores.items()}})
        alternatives.append([(a, r[0]) for a, r in scores.items() if i != index and arm != 'free'
                             and (a == 2 or arm != 'local')])
    plan = gf['optimize'](cards, alternatives, False, 6-(cards[index][3] if index is not None else 0))
    if index is not None:
        plan[index] = 1
    return plan, index, predictions


def draw(seed, t, shifted, reverse):
    rng = Random(f'gv-sample-{seed}-{t}')
    groups = [0]*8+[1]*3+[2]
    rng.shuffle(groups)
    cards, replies, outcomes, observations = [], [], [], []
    for i, g in enumerate(groups):
        truth, high = rng.random() < .84, rng.randrange(2) == 1
        uses = rng.randrange(7)+(6 if high else 0)
        known = rng.randrange(8)
        key = f'gv-{seed}-{t}-{i}'
        c, r, *_ = gf['draw'](key, truth, high, shifted)
        separate = Random('gv-third-'+key)
        absent, wrong = separate.random() < .10, separate.random() < .04
        answer = 1 if truth != wrong else -1
        r[1] = 0 if absent else -answer if reverse and g == 2 else answer
        cards.append(c)
        replies.append(r)
        outcomes.append((truth, uses))
        observations.append((truth if known else None, uses))
    return groups, cards, replies, outcomes, observations


def replay(seed, reverse, prior, blank):
    rng = Random(f'gv-time-{seed}')
    start = rng.randint(5, 9)
    end = start+rng.randint(9, 13)
    memories = {a: {k: gr['Memory'](prior if a == 'prior' else blank, a)
                    for k in ((0, 1, 2, -1) if a == 'pooled' else range(3))} for a in ARMS}
    used = {a: Counter() for a in ARMS}
    totals = [{a: [0]*14 for a in ARMS} for _ in range(3)]
    timeline, pending = [], []
    for t in range(32):
        if t >= 2:
            for a, rows in pending[t-2].items():
                for group, args in rows.items():
                    memories[a][group].close(*args)
        labels, cards, replies, outcomes, obs = draw(seed, t, start <= t < end, reverse)
        traces, due, correct = {}, {}, {}
        for arm, members in memories.items():
            current = {k: v.current() for k, v in members.items()}
            models = {k: n for k, (n, _) in current.items()}
            if arm == 'pooled':
                for k in range(3):
                    global_ = models[-1].copy()
                    for high in (True, False):
                        for feature in ('u', 'n'):
                            global_[feature, high] = models[k][feature, high]
                    models[k] = global_
            plan, pos, scores = options(labels, cards, used[arm], models, arm, f'gv-probe-{seed}-{t}')
            used[arm].update(k for k, a in zip(labels, plan) if a == 1)
            paid = [r[a] for r, a in zip(replies, plan)]
            flags = [(s[0][0], s[a][r]) for s, a, r in zip(scores, plan, paid)]
            correct[arm] = gr['answers'](cards, outcomes, plan, flags)
            traces[arm] = plan, pos, paid, flags, [v for _, v in current.values()]
            actual = [(c, a, r, *o) for c, a, r, o in zip(cards, plan, paid, obs)]
            due[arm] = {k: (current[k][1], mem.candidates(),
                            [row for i, row in enumerate(actual) if k == -1 or labels[i] == k])
                        for k, mem in members.items()}
        timeline.append(traces)
        pending.append(due)
        for k in range(3):
            def local(xs):
                return [x for x, g in zip(xs, labels) if g == k]
            def size(hits):
                return sum(labels[i] == k for i, _ in hits)
            for a, (plan, reserved, paid, flags, _) in traces.items():
                row = gf['tally'](*map(local, (cards, outcomes, plan, paid, flags)))
                forced = reserved is not None and labels[reserved] == k
                row.extend([int(forced), cards[reserved][3] if forced else 0,
                            size(correct[a]-correct['no_rare']), size(correct['no_rare']-correct[a])])
                totals[k][a] = [x+y for x, y in zip(totals[k][a], row)]
    return [seed, start, end, totals, digest(wire(timeline))]


def verify():
    raw = Path(__file__).with_name('groups11gv.json').read_bytes()
    reports = {}
    prior, blank = gr['initial'](), neutral()
    for view in ('aligned', 'reversed'):
        rows = [replay(s, view == 'reversed', prior, blank) for s in range(1256, 1288)]
        groups = [gf['summary']([r[3][k] for r in rows], ARMS) for k in range(3)]
        all_rows = [{a: [sum(r[3][k][a][i] for k in range(3)) for i in range(14)]
                     for a in ARMS} for r in rows]
        reports[view] = dict(rows=rows, groups=groups, summary=gf['summary'](all_rows, ARMS))
    fields = gf['FIELDS']+('probes', 'probe_cost', 'new_vs_no_rare', 'lost_vs_no_rare')
    result = dict(schema='vw-gv-1', published=0, calibration=gf['PIN'], reports=reports,
                  fields=fields, passed=all(v['summary']['passed'] for v in reports.values()))
    if digest(raw) != PIN or wire(result)+b'\n' != raw:
        raise ValueError('inconsistent GV evidence')
    print('GV matched 245760 decisions across three populations, delayed evidence and probe fees')


if __name__ == '__main__':
    verify()
