"""Pay for extra evidence now, see its effects two periods later, then restart."""
from pathlib import Path
from random import Random
import sys

from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode, pin
from vibeweights.continuity11hc import Account, COMPARISONS, School
from vibeweights.groups11gv import Cohort, cells
if __package__:
    from . import groups11gv as gv
else:
    import groups11gv as gv

gf = gv.gf
SEEDS = range(1292, 1316)
ARMS = ('hc', 'balanced', 'skip', 'prior', 'local', 'free', 'hg', 'short',
        'unseen', 'penalty', 'hk', 'flex', 'share')
ANCHORS = {'hc': 'skip', 'hg': 'hc', 'hk': 'hg'}
FIELDS = gf.FIELDS+('probes', 'probe_cost', 'new_vs_anchor', 'lost_vs_anchor')
FOLDER = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11gz'


def batch(seed, t, switch):
    rng = Random(f'hc-sample-{seed}-{t}')
    labels = [0]*8+[1]*3+[2]
    rng.shuffle(labels)
    cards, suppliers, outcomes, feedback = [], [], [], []
    for i, k in enumerate(labels):
        key = f'hc-{seed}-{t}-{i}'
        truth, high = rng.random() < .84, bool(rng.randrange(2))
        uses = rng.randrange(7)+6*(high != switch)
        observed = rng.random() < (.15 if switch else .875)
        c, own, _ = gf.scene(key, truth, high, switch)
        cards.append(c)
        suppliers.append(gv.source(key, truth, switch and k == 2, own))
        outcomes.append((truth, uses))
        feedback.append((truth if observed else None, uses))
    return tuple(labels), tuple(cards), suppliers, outcomes, tuple(feedback)


def choose(learner, arm, labels, cards, suppliers, account):
    limit = account.limit(arm)
    if isinstance(learner, School):
        path, probes, rate = learner.choose(labels, cards, account)
    else:
        path, pos = learner.plan(labels, cards, limit=limit)
        probes, rate = (() if pos is None else (pos,)), 0
    replies = gf.execute(cards, suppliers, path, limit=limit)
    tickets, flags = learner.issue(labels, cards, path, replies, limit=limit)
    fee = sum(c.price(a) for c, a in zip(cards, path, strict=True))
    after = account.advance(arm, fee, rate)
    trace = (path, probes, replies, flags, [v.chosen for v in tickets.values()],
             limit, account.reserve(arm), rate, fee)
    return after, trace, tickets


def tally(totals, trace, cards, outcomes, labels, prior):
    for k, table in enumerate(totals):
        ids = cells(labels, k)
        local, truth = ([seq[i] for i in ids] for seq in (cards, outcomes))
        plans = {a: [v[0][i] for i in ids] for a, v in trace.items()}
        flags = {a: [v[3][i] for i in ids] for a, v in trace.items()}
        for arm, (_, probes, replies, *_) in trace.items():
            anchor = ANCHORS.get(arm, 'prior')
            plans['frozen'], flags['frozen'] = plans[anchor], flags[anchor]
            paid = gf.settled(local, plans[arm], (replies[i] for i in ids), truth)
            row = gf.score(paid, prior, arm, overrides=flags[arm])
            sample = [cards[i].third for i in probes if i in ids]
            row.extend((len(sample), sum(sample)))
            row.extend(gv.gr.gl.delta(local, truth, plans, flags, arm))
            gv.gr.add(table[arm], row)


def episode(seed, changed, prior):
    budget_seed = 1000+seed-SEEDS.start
    clock = Random(f'hk-budget-{budget_seed}')
    begin = clock.randint(4, 7)
    end = begin+clock.randint(8, 11)
    agents = {a: Cohort(prior, a) if a in ('balanced', 'prior', 'local', 'free')
              else School(prior, a) for a in ARMS}
    accounts = {a: Account() for a in ARMS}
    summaries = [{a: [0]*len(FIELDS) for a in ARMS} for _ in range(3)]
    budgets = {a: [0, 0, 0, 0] for a in ARMS}
    queue, history = {}, []
    for t in range(24):
        if t in queue:
            for a, reports in queue.pop(t).items():
                agents[a].settle(reports)
        labels, cards, suppliers, outcomes, observed = batch(seed, t, changed and begin <= t < end)
        trace, due = {}, {}
        for arm, agent in agents.items():
            before = accounts[arm]
            after, trace[arm], receipts = choose(agent, arm, labels, cards, suppliers, before)
            accounts[arm] = after
            due[arm] = {k: (v.key, tuple(observed[i] for i in cells(labels, k)))
                        for k, v in receipts.items()}
            debit = trace[arm][-1]
            gv.gr.add(budgets[arm], (debit, max(0, debit-4), int(before.reserve(arm) > 0),
                                     before.left-debit if t%3 == 2 else 0))
        queue[t+2] = due
        tally(summaries, trace, cards, outcomes, labels, prior)
        history.append(trace)
    for a, (paid, _, _, expired) in budgets.items():
        if paid+expired != 96 or paid != sum(g[a][3] for g in summaries):
            raise ArithmeticError('account did not reconcile')
        for g in summaries:
            if g[a][0]-g[a][-2]+g[a][-1] != g[ANCHORS.get(a, 'prior')][0]:
                raise ArithmeticError('mismatched uses')
    return [seed, budget_seed, begin, end, summaries, budgets, pin(encode(history))]


def experiment(seeds=SEEDS):
    seeds = gf.starts(seeds, SEEDS)
    prior = Model.fit(gf.calibration())
    reports = {}
    for view in ('stable', 'change'):
        rows = [episode(s, view == 'change', prior) for s in seeds]
        totals = [{a: list(map(sum, zip(*(g[a] for g in r[4]), strict=True)))
                   for a in ARMS} for r in rows]
        summaries, passes = {}, {}
        for arm, others in COMPARISONS.items():
            main = summaries[arm] = gf.summary(totals, (arm, *others))
            rare = sum(gf.net(r[4][2][arm])-gf.net(r[4][2][ANCHORS[arm]]) for r in rows)
            main['rare_margin'] = rare
            passes[arm] = main['passed'] and rare >= 0
        reports[view] = dict(rows=rows, summaries=summaries, passed=passes)
    return dict(schema='vw-hc-1', published=0, calibration=gf.GF_PIN, reports=reports,
                anchors=ANCHORS, fields=FIELDS, accounts=['paid', 'over_four', 'priced', 'expired'])


def run():
    if __package__:
        from . import school11ho as ho
    else:
        import school11ho as ho
    source = (FOLDER/'classroom11hb.json').read_bytes()
    recovery = ho.replay_hb(source)
    return dict(**experiment(), recovery=recovery)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: continuity11hc.py')
    print(encode(run()).decode())
