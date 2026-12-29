"""Follow-up to partial, different coverage per sender with a single damaged reading."""
from dataclasses import replace
from random import Random
import sys

from vibeweights.calibration11he import basis, coefficients
from vibeweights.fusion11gp2 import Use, fit
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import frames11ha as ha
else:
    import frames11ha as ha

gp, gh, Head = ha.gp, ha.gh, ha.Head
TRAIN = range(29000, 29064)
EXAM = range(29100, 29196)
WORLDS = ('aligned', 'uneven')
ARMS = ('target', 'mean', 'gh', 'gp2', 'pooled', 'split')


def provide(seed, data, world):
    if world not in WORLDS:
        raise ValueError('unknown channel condition')
    weak = Random(f'he-weak-{seed}').choice(gp.SOURCES)
    narrow = Random(f'he-thin-{seed}').choice(gp.SOURCES)
    victim = Random(f'he-fault-{seed}').choice(gp.SOURCES)
    market, readings, maps = {}, [], {}
    for j, s in enumerate(gp.SOURCES):
        rules = {}
        for w, v in data[1].items():
            flip = Random(f'he-flip-{seed}-{w}').sample(range(9), 3) if world == 'uneven' and s == weak else ()
            rules[w] = tuple(-x if i in flip else x for i, x in enumerate(v))
        raw = ha.lab.train_export(seed, 'aligned', data[0], rules, j, gp.WORDS)
        rng = Random(f'he-axis-{seed}-{s}')
        frame = ha.Frame(tuple(i*rng.choice((-1, 1)) for i in rng.sample(range(1, 10), 9)))
        holes = rng.sample(range(9), 4 if s == narrow else 2)
        fault = (rng.randrange(6), rng.choice([i for i in range(9) if i not in holes])) if s == victim else None
        probes = []

        def send(q):
            return tuple(0 if i in holes else z for i, z in enumerate(frame.forward(q)))

        def sensor(q):
            index = len(probes)
            probes.append(q)
            return tuple(-z if (index, i) == fault else z for i, z in enumerate(send(q)))
        maps[s] = ha.frames.measure(9, sensor, 'adaptive')
        gh.require(maps[s].axes == tuple(0 if i in holes else a for i, a in enumerate(frame.axes)),
                   'incorrect mapping')
        readings.append([len(probes), maps[s].axes])
        for w, v in Head.restore(raw, pin(raw)).weights:
            market[s, w] = (maps[s], Head.build({w: send(v)}).pack())
    states, _, prices, _ = ha.study(seed, data, 'hi', 28, (market, readings))
    return states, maps, prices


def teach(starts):
    records = [[], []]
    for seed in starts:
        data = gp.materials(seed)
        for world in WORLDS:
            states, maps, _ = provide(seed, data, world)
            for t, state in enumerate(states):
                tasks = data[-1][t:24:2]
                answers = state.head().solve(tasks)
                for k in (0, 1):
                    design = basis(state, maps, bool(k))
                    for (w, x), answer in zip(tasks, answers, strict=True):
                        features = tuple(dot(x, v) for v in zip(*design[w], strict=True))
                        use = Use(features, answer)
                        records[k].append(use.observe(answer == int(dot(data[1][w], x) < 0)))
    return tuple(fit(r)[0] for r in records), pin(wire(records))


def run(train=TRAIN, exam=EXAM):
    gh.validate(train, TRAIN)
    gh.validate(exam, EXAM)
    weights, training = teach(train)
    rows, jobs, plans, expected = [], [], [], []
    for seed in exam:
        data = gp.materials(seed)
        local = ha.study(seed, data, 'hi', 28, ({}, []), target=True)[0]
        for world in WORLDS:
            states, maps, prices = provide(seed, data, world)
            heads = []
            for t, state in enumerate(states):
                heads.extend((local[t].head(), state.head(), replace(state, mode='gh').head(), ha.combine(state, ha.FIT)))
                heads.extend(Head.build(coefficients(basis(state, maps, bool(k)), beta))
                             for k, beta in enumerate(weights))
            tasks = data[-1]
            jobs.append(ha.lab.job(heads, tasks))
            plans.append([h.solve(tasks) for h in heads])
            expected.append([int(dot(data[1][w], x) < 0) for w, x in tasks])
            rows.append([seed, world, prices])
    actual, replay = ha.lab.restart(jobs)
    gh.require(wire(actual) == wire(plans), 'changed result after isolated restart')
    for row, correct, outputs in zip(rows, expected, actual, strict=True):
        row.append(gp.scores(correct, outputs))
    summary = {}
    for world in WORLDS:
        sets = [r[3] for r in rows if r[1] == world]
        triples = [[int(v[6:], 16).bit_count() for v in r] for r in sets]
        singles = [[int(v[:6], 16).bit_count() for v in r] for r in sets]
        diff = {a: gh.diff([r[-1]-r[6+i] for r in triples]) for i, a in enumerate(ARMS[:-1])}
        summary[world] = dict(triples=list(map(sum, zip(*triples, strict=True))),
                              singles=list(map(sum, zip(*singles, strict=True))), diff=diff,
                              passed=all(d > 0 and w > l for d, w, l, *_ in diff.values()))
    return dict(schema='vw-he-1', training=training, weights=weights, arms=ARMS, rows=rows,
                replay=replay, summary=summary, passed=all(v['passed'] for v in summary.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: calibration11he.py')
    print(wire(run()).decode())
