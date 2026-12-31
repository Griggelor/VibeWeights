"""Price one paid question or one HX replay against waiting on the IF head."""
from random import Random
import sys

from vibeweights import query11iu as iu
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import effort11hy as lab
else:
    import effort11hy as lab

ht, W = lab.ht, lab.W
TRAIN = range(27008, 27136)
TEST = range(27136, 27168)
ARMS = ('learned', 'if', 'error_ask', 'error_replay', 'hx', 'no_ask', 'no_replay',
        'free', 'random', 'late', 'absent', 'wrong')


def reserve(seed, prep):
    """Eight candidates plus separate paid evaluation material by activity."""
    data, _, _, _, _, visits = prep
    pools, rest = {}, {}
    for w, spare in ht.lab.fresh(data[0]).items():
        unused = [x for x in spare if x not in visits[w]]
        Random(f'iu-{seed}-{w}').shuffle(unused)
        pools[w] = tuple(unused[:8])
        rest[w] = iter(unused[8:])
        if (len(unused) < 8+data[3][w] or len(set(unused)) != len(unused)
                or set(unused).intersection(x for k, x in data[-1] if k == w)):
            raise ValueError('invalid phase separation')
    follow = tuple((w, next(rest[w])) for leave in W for _ in range(24-data[3][leave])
                   for w in W if w != leave)
    if len(follow) != 72:
        raise ArithmeticError('incomplete follow-up')
    return pools, follow


def offers(states, demand, pools):
    return tuple(iu.propose(s, demand[s.word], pools[s.word]) for s in states)


def ask(state, x, report, mode='clean'):
    if mode not in ('clean', 'wrong', 'late', 'absent'):
        raise ValueError('unknown channel')
    q = iu.Question(state, x)
    t = q.ticket
    delayed = None
    if mode == 'late':
        delayed = lambda: q.settle(t, report(state.word, t))
        feedback = None
    elif mode == 'absent':
        feedback = None
    else:
        feedback = report(state.word, t)
        if type(feedback) is not bool:
            raise ValueError('invalid response')
        if mode == 'wrong':
            feedback = not feedback
    row = q.settle(t, feedback)
    code = {'absent': -1, 'late': -2}.get(mode, feedback)
    return row, [1+W.index(state.word), ht.bits(v > 0 for v in x), int(code),
                 1+len(state.lessons)], delayed


def pay_for_replay(state, invoice):
    bill = invoice(state, lambda: False)
    if (type(bill) is not lab.effort.Replay or bill.snapshot is not state
            or bill.rows is None):
        raise ValueError('incomplete or foreign replay')
    return bill.rows[-1], bill.work


def teacher(goal):
    return lambda w, ticket: ticket.answer == int(dot(goal[w], ticket.feature) < 0)


def teach(seed, beta, router):
    family = lab.FAMILIES[seed % 2]
    prep = ht.prepare(seed, family)
    pools, follow = reserve(seed, prep)
    goal, _, lessons = lab.stream(seed, family, lab.WORLDS[seed//2 % 8], prep)
    states, actions = lab.learn(prep, lessons, beta)
    invoice = lab.invoice(prep, beta, router)
    base = {s.word: s.bank for s in states}
    heads = [base]
    traces = []
    for offer in offers(states, prep[0][3], pools):
        s = offer.state
        queried, receipt, _ = ask(s, offer.question, teacher(goal))
        replayed, work = pay_for_replay(s, invoice)
        heads.extend((base | {s.word: queried}, base | {s.word: replayed}))
        traces.append([offer.features, receipt, work])
    # Commit all forecasts before paying for the same 72 binary IF outcomes.
    forecasts = [ht.lab.t.Head.build(rows).solve(follow) for rows in heads]
    action = forecasts[0]
    feedback = [a == int(dot(goal[w], x) < 0) for a, (w, x) in zip(action, follow, strict=True)]
    totals = []
    for plan in forecasts:
        hits = [(a == b) == ok for a, b, ok in zip(plan, action, feedback, strict=True)]
        totals.append(sum(all(hits[i:i+3]) for i in range(0, 72, 3)))
    for i, trace in enumerate(traces):
        trace.append((totals[0], *totals[1+2*i:3+2*i]))
    return seed, actions, traces, format(ht.bits(action), '018x'), format(ht.bits(feedback), '018x')


def execute(arm, states, grants, pools, invoice, report):
    rows = {s.word: s.bank for s in states}
    if arm == 'hx':
        work = 0
        for s in states:
            rows[s.word], charge = pay_for_replay(s, invoice)
            work += charge
        return rows, [9, -1, -1, work], None
    action, offer = grants.get(arm, grants['learned'])
    if arm == 'if' or action == 'wait':
        return rows, [0, -1, -1, 0], None
    s = offer.state
    if action == 'replay':
        rows[s.word], work = pay_for_replay(s, invoice)
        return rows, [5+W.index(s.word), -1, -1, work], None
    x = pools[s.word][0] if arm == 'random' else offer.question
    mode = arm if arm in ('wrong', 'late', 'absent') else 'clean'
    rows[s.word], bill, delayed = ask(s, x, report, mode)
    return rows, bill, delayed


def trial(seed, family, world, prep, beta, router, coef, pools):
    goal, _, lessons = lab.stream(seed, family, world, prep)
    states, actions = lab.learn(prep, lessons, beta)
    options = offers(states, prep[0][3], pools)
    # Choose every arm before any extra query or replay, including controls.
    grants = {k: iu.choose(options, coef, k) for k in ARMS
              if k not in ('if', 'hx', 'random', 'late', 'absent', 'wrong')}
    # Share only identical, already chosen bills in the deterministic comparison.
    # The clock harness instead runs every arm independently with cold caches.
    calculate = lab.invoice(prep, beta, router)
    cache = {}

    def invoice(state, expired):
        if state.word not in cache:
            cache[state.word] = calculate(state, expired)
        return cache[state.word]

    models, bills = [], []
    for arm in ARMS:
        rows, bill, delayed = execute(arm, states, grants, pools, invoice, teacher(goal))
        models.append(ht.lab.t.Head.build(rows))
        bills.append(bill)
        if delayed is not None:
            try:
                delayed()
            except ValueError as exc:
                if str(exc) != 'wrong or repeated contact':
                    raise
            else:
                raise ArithmeticError('late feedback accepted')
    tasks = prep[0][-1]
    plans = [h.solve(tasks) for h in models]
    targets = [int(dot(goal[w], x) < 0) for w, x in tasks]
    masks = [format(ht.bits(a == b for a, b in zip(plan, targets, strict=True)), '024x')
             for plan in plans]
    record = (seed, family, world, W.index(prep[4]), actions, bills, masks)
    return record, ht.gp.lab.job(models, tasks), plans


def run(training=TRAIN, tests=TEST):
    ht.gp.gh.validate(training, TRAIN)
    ht.gp.gh.validate(tests, TEST)
    beta, router = ht.lab.coefficients(), lab.hx.train()
    traces = [teach(i, beta, router) for i in training]
    coef = iu.fit((x, counts) for _, _, rows, _, _ in traces for x, _, _, counts in rows)
    records, checks = [], []
    for family in lab.FAMILIES:
        jobs, expected = [], []
        for seed in tests:
            prep = ht.prepare(seed, family)
            pools, _ = reserve(seed, prep)
            for world in lab.WORLDS:
                row, job, plans = trial(seed, family, world, prep, beta, router, coef, pools)
                records.append(row)
                jobs.append(job)
                expected.append(plans)
        received, check = ht.gp.lab.restart(jobs)
        if wire(received) != wire(expected) or check != pin(wire(expected)):
            raise ArithmeticError('changed standalone output')
        checks.append(check)
    return dict(schema='vw-query-1', published=0, base=lab.hx.REFERENCE, price=iu.PRICE,
                training=traces, coefficients=coef, arms=ARMS, rows=records, checks=checks)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
