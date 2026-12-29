"""Variable group sizes and a first third-party test financed out of current funds."""
from random import Random
import sys

from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode, pin
from vibeweights.groups11gv import ARMS, Cohort, cells
if __package__:
    from . import signals11gr as gr
else:
    import signals11gr as gr

gf = gr.gf
SEEDS = range(1256, 1288)
VIEWS = ('aligned', 'reversed')
FIELDS = gf.FIELDS+('probes', 'probe_cost', 'new_vs_no_rare', 'lost_vs_no_rare')


def source(key, truth, flipped, own):
    def buy(action):
        if action == 2:
            return own(2)
        if action != 1:
            raise ValueError('unpaid call')
        rng = Random('gv-third-'+key)
        if rng.random() < .10:
            return 0
        return 1 if truth ^ flipped ^ (rng.random() < .04) else -1
    return buy


def batch(seed, t, shifted, reverse):
    rng = Random(f'gv-sample-{seed}-{t}')
    labels = [0]*8+[1]*3+[2]
    rng.shuffle(labels)
    cards, suppliers, outcomes, feedback = [], [], [], []
    for i, k in enumerate(labels):
        key = f'gv-{seed}-{t}-{i}'
        truth, hot = rng.random() < .84, bool(rng.randrange(2))
        uses = rng.randrange(7)+6*hot
        observed = rng.randrange(8) != 0
        c, own, _ = gf.scene(key, truth, hot, shifted)
        cards.append(c)
        suppliers.append(source(key, truth, reverse and k == 2, own))
        outcomes.append((truth, uses))
        feedback.append((truth if observed else None, uses))
    return tuple(labels), tuple(cards), suppliers, outcomes, tuple(feedback)


def choose(agents, labels, cards, suppliers, lottery):
    trace, contacts = {}, {}
    for a, customer in agents.items():
        plan, probe = customer.plan(labels, cards, lottery=lottery)
        replies = gf.execute(cards, suppliers, plan, limit=6)
        tickets, flags = customer.issue(labels, cards, plan, replies)
        contacts[a] = {k: r.key for k, r in tickets.items()}
        trace[a] = plan, probe, replies, flags, [v.chosen for v in tickets.values()]
    return trace, contacts


def collect(traces, ids, cards, outcomes, prior, total):
    local = [cards[i] for i in ids]
    labels = [outcomes[i] for i in ids]
    plans = {a: [r[0][i] for i in ids] for a, r in traces.items()}
    flags = {a: [r[3][i] for i in ids] for a, r in traces.items()}
    plans['frozen'], flags['frozen'] = plans['no_rare'], flags['no_rare']
    for a, (_, slot, replies, _, _) in traces.items():
        rows = gf.settled(local, plans[a], (replies[i] for i in ids), labels)
        stats = gf.score(rows, prior, a, overrides=flags[a])
        stats.extend((int(slot in ids), cards[slot].third if slot in ids else 0))
        stats.extend(gr.gl.delta(local, labels, plans, flags, a))
        gr.add(total[a], stats)


def episode(seed, reverse, prior):
    agents = {a: Cohort(prior, a) for a in ARMS}
    timing = Random(f'gv-time-{seed}')
    begin = timing.randint(5, 9)
    end = begin+timing.randint(9, 13)
    queue, history = {}, []
    totals = [{a: [0]*len(FIELDS) for a in ARMS} for _ in range(3)]
    for t in range(32):
        if t in queue:
            contacts, sent = queue.pop(t)
            for a, learner in agents.items():
                learner.settle({k: (v, sent[k]) for k, v in contacts[a].items()})
        labels, cards, suppliers, outcomes, feedback = batch(seed, t, begin <= t < end, reverse)
        traces, contacts = choose(agents, labels, cards, suppliers, f'gv-probe-{seed}-{t}')
        history.append(traces)
        sent = {-1: feedback}
        for k, total in enumerate(totals):
            idx = cells(labels, k)
            sent[k] = tuple(feedback[i] for i in idx)
            collect(traces, idx, cards, outcomes, prior, total)
        queue[t+2] = contacts, sent
    for total in totals:
        if any(r[0]-r[12]+r[13] != total['no_rare'][0] or r[10] > 8 for r in total.values()):
            raise ArithmeticError('misaligned decisions or duplicate exploration')
    return [seed, begin, end, totals, pin(encode(history))]


def run(seeds=SEEDS):
    seeds = gf.starts(seeds, SEEDS)
    prior = Model.fit(gf.calibration())
    reports = {}
    for view in VIEWS:
        rows = [episode(s, view == 'reversed', prior) for s in seeds]
        groups = [gf.summary([r[3][k] for r in rows], ARMS) for k in range(3)]
        series = [{a: list(map(sum, zip(*(g[a] for g in r[3])))) for a in ARMS} for r in rows]
        reports[view] = dict(rows=rows, groups=groups, summary=gf.summary(series, ARMS))
    return dict(schema='vw-gv-1', published=0, calibration=gf.GF_PIN, reports=reports,
                fields=FIELDS, passed=all(v['summary']['passed'] for v in reports.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: groups11gv.py')
    print(encode(run()).decode())
