"""When does paying for a second answer or a channel check beat one question?"""
from random import Random
import sys

from vibeweights.specialists11gh import dot, wire

if __package__:
    from . import query11iu as q
else:
    import query11iu as q

TRAIN = range(27180, 27308)
TEST = range(27308, 27340)
ARMS = ('learned', 'if', 'error', 'double', 'demand', 'simple', 'forced')
LEVELS = ('clean', 'eighth', 'quarter', 'half', 'shock')
W, lab = q.W, q.lab


def classroom(seed, beta):
    f = lab.FAMILIES[seed % 2]
    prep = q.ht.prepare(seed, f)
    pools, tasks = q.reserve(seed, prep)
    goal, _, lessons = lab.stream(seed, f, lab.WORLDS[seed//2 % 8], prep)
    states, _ = lab.learn(prep, lessons, beta)
    base = {s.word: s.bank for s in states}
    models = [base]
    traces = []
    for option in q.offers(states, prep[0][3], pools):
        s = option.state
        bills = []
        for mode in ('clean', 'wrong'):
            row, receipt, _ = q.ask(s, option.question, q.teacher(goal), mode)
            models.append(base | {s.word: row})
            bills.append(receipt)
        traces.append([option.features, bills])
    plans = [q.ht.lab.t.Head.build(rows).solve(tasks) for rows in models]
    observed = [a == int(dot(goal[w], x) < 0) for a, (w, x) in zip(plans[0], tasks, strict=True)]
    totals = []
    for plan in plans:
        ok = [(a == b) == hit for a, b, hit in zip(plan, plans[0], observed, strict=True)]
        totals.append(sum(all(ok[i:i+3]) for i in range(0, 72, 3)))
    for i, trace in enumerate(traces):
        trace.append((totals[0], *totals[1+2*i:3+2*i]))
    return seed, traces, f'{q.ht.bits(plans[0]):018x}', f'{q.ht.bits(observed):018x}'


def select(options, demand, coef, sums, n, checks):
    """Only outcomes of the eight known-answer checks are visible here."""
    if type(checks) is not tuple or len(checks) != 8 or any(type(v) is not bool for v in checks):
        raise ValueError('incomplete or nonbinary channel checks')
    good = 1+sum(checks)

    def gain(o):
        return good*dot(o.features, coef[0])+(10-good)*dot(o.features, coef[1])

    best = min(options, key=lambda o: (-gain(o), o.state.word))
    error = min(options, key=lambda o: (-o.state.signals[9], o.state.word))
    busy = max(options, key=lambda o: demand[o.state.word])
    simple = good*sums[0]+(10-good)*sums[1] > n
    return {'learned': best if gain(best) > 10*q.iu.PRICE else None,
            'if': None, 'error': error, 'double': error, 'demand': busy,
            'simple': error if simple else None, 'forced': best}


def channel(seed, family, world, level):
    """Eight paid pilot bits followed by two independently corrupted reports."""
    rng = Random(f'iu-channel-{seed}-{family}-{world}')
    pilot = (0, 1, 2, 4, 0)[LEVELS.index(level)]
    live = 4 if level == 'shock' else pilot
    checks = tuple(rng.randrange(8) >= pilot for _ in range(8))
    return checks, tuple(rng.randrange(8) < live for _ in range(2))


def apply(option, repeat, receive):
    """Two reports refer to one ticket. In a conflict neither becomes a label."""
    s = option.state
    question = q.iu.Question(s, option.question)
    ticket = question.ticket
    first = receive(s.word, ticket, 0)
    second = receive(s.word, ticket, 1) if repeat else first
    if type(first) is not bool or type(second) is not bool:
        raise ValueError('invalid channel reply')
    accepted = first if first == second else None
    row = question.settle(ticket, accepted)
    if accepted is None and row != s.bank:
        raise ArithmeticError('conflict modified weights')
    return row, int(accepted) if accepted is not None else -1


def trial(seed, family, world, prep, beta, coef, sums, n, pools):
    truth, _, lessons = lab.stream(seed, family, world, prep)
    states, _ = lab.learn(prep, lessons, beta)
    options = q.offers(states, prep[0][3], pools)
    base = {s.word: s.bank for s in states}
    tasks = prep[0][-1]
    goals = [int(dot(truth[w], x) < 0) for w, x in tasks]
    report = q.teacher(truth)
    results = []
    for level in LEVELS:
        checks, faults = channel(seed, family, world, level)
        choices = select(options, prep[0][3], coef, sums, n, checks)

        def receive(w, ticket, index):
            return report(w, ticket) != faults[index]

        actions = []
        for arm in ARMS:
            o = choices[arm]
            cost = 8 if arm in ('learned', 'forced', 'simple') else 0
            rows = base.copy()
            index, answer = -1, -1
            if o is not None:
                index = W.index(o.state.word)
                rows[o.state.word], answer = apply(o, arm == 'double', receive)
                cost += 2 if arm == 'double' else 1
            plan = q.ht.lab.t.Head.build(rows).solve(tasks)
            mask = q.ht.bits(a == b for a, b in zip(plan, goals, strict=True))
            actions.append((index, answer, cost, f'{mask:024x}'))
        results.append((q.ht.bits(checks), q.ht.bits(faults), actions))
    return seed, family, world, results


def run(training=TRAIN, tests=TEST):
    q.ht.gp.gh.validate(training, TRAIN)
    q.ht.gp.gh.validate(tests, TEST)
    beta = q.ht.lab.coefficients()
    traces = [classroom(seed, beta) for seed in training]
    examples = [(x, scores) for _, rows, _, _ in traces for x, _, scores in rows]
    coef = q.iu.fit(examples)
    sums = [sum(counts[k]-counts[0] for _, counts in examples) for k in (1, 2)]
    rows = []
    for f in lab.FAMILIES:
        for i in tests:
            prep = q.ht.prepare(i, f)
            pools, _ = q.reserve(i, prep)
            for world in lab.WORLDS:
                rows.append(trial(i, f, world, prep, beta, coef, sums, len(examples), pools))
    return dict(schema='vw-query-check-1', published=0, training=traces, coefficients=coef,
                sums=sums, arms=ARMS, levels=LEVELS, rows=rows)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
