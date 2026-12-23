"""Hidden stream and external scorer. The controller gets only observed evidence."""
import json
import numpy as np
from life11as import digest, require, encode, target, Agency
from vibeweights.trust11at import Memory, Risk, choose, execute, probes, experiment
from vibeweights.method11as import Method

RULES = ('random', 'prior', 'age', 'conflict', 'uncertainty', 'learned')


def schedule(seed, split, ticks):
    rng = np.random.default_rng([seed, 711, split])
    start = np.array([target(i, True) for i in range(4)])
    truth = start.copy()
    phases = ['stable']*4
    for t in range(ticks):
        for i in range(4):
            if rng.random() < .13:
                phases[i] = rng.choice(['slow', 'jump', 'return', 'stable'])
                if phases[i] == 'jump':
                    truth[i] = (np.concatenate([rng.permutation(4) for _ in range(2)]) if split != 2
                                else rng.integers(4, size=8))
                    if split == 2:
                        truth[i, 1] = truth[i, 0]
                elif phases[i] == 'return':
                    truth[i] = start[i]
            if phases[i] == 'slow' and rng.random() < .25:
                a, b = 4*rng.integers(2)+rng.choice(4, 2, replace=False)
                truth[i, [a,b]] = truth[i, [b,a]]
        yield truth.copy(), list(phases), rng.integers(8, size=4).tolist(), rng.random(32)


def routes_of(line):
    return [Method.load(json.dumps(d)).path() for d in line['state']['methods']]


def apply(tables, routes):
    # The third role is the adjacent stream's first operation, as in PT11AS.
    m = np.asarray(tables).reshape(4, 2, 4)
    ops = np.concatenate((m, np.roll(m[:, :1], -1, axis=0)), axis=1)
    result = []
    for path in routes:
        x = np.broadcast_to(np.arange(4), (4, 4))
        for op in path:
            x = np.take_along_axis(ops[:, op], x, axis=1)
        result.append(x)
    return np.stack(result, axis=1)


def run(seed, line, split, risk, rule, context='hidden', ticks=256, restart=True):
    routes = routes_of(line)
    archive = np.array(line['state']['heads'])
    policy = Agency.load(line['policy'])
    prior = np.linalg.solve(policy.gram, policy.rhs)
    memory = [Memory(w) for w in archive[:4]]
    cache = [{} for _ in memory]
    # The informed control gets the correct identity, never an unseen table's values.
    if context == 'informed':
        for i in range(4):
            cache[i][tuple(target(i, True))] = memory[i]
    beta = risk.weights()
    records, scores, extensions = [], [], []
    paired = {k:np.zeros(4, int) for k in RULES}
    for t, (truth, phases, cues, noise) in enumerate(schedule(seed, split, ticks)):
        if restart and t and t % 64 == 0:
            memory = [Memory.load(json.loads(encode(m.save()))) for m in memory]
            if context == 'informed':
                cache = [{k:Memory.load(json.loads(encode(v.save()))) for k,v in c.items()}
                         for c in cache]
        if context == 'informed':
            for i, c in enumerate(cache):
                key = tuple(truth[i])
                if key not in c:
                    c[key] = Memory(memory[i].head.w)
                memory[i] = c[key]
        active = archive if context == 'hidden' else None
        available = np.ones(32, bool)
        for i, m in enumerate(memory):
            m.advance()
            m.observe(cues[i], int(truth[i, cues[i]]), active)
            available[8*i+cues[i]] = False
        z = np.vstack([m.features(archive) for m in memory])
        before = np.stack([m.head.w.argmax(-1) for m in memory])
        choice = choose(z, available, rule, beta, noise, prior)
        i, r = divmod(choice, 8)
        score = float(np.clip(z[choice]@beta, 0., 1.))
        # Fix every hypothetical question before revealing a single response.
        if rule == 'learned' and context == 'hidden':
            plans = {k:divmod(choose(z, available, k, beta, noise, prior), 8) for k in RULES}
            for k, (j, b) in plans.items():
                branch = Memory.load(memory[j].save())
                branch.observe(b, int(truth[j,b]), active)
                hypothetical = before.copy()
                hypothetical[j] = branch.head.w.argmax(-1)
                error = before[j,b] != truth[j,b]
                silent = not z[8*j:8*j+8, 2].any()
                paired[k] += [int((apply(hypothetical, routes) == apply(truth, routes)).sum()),
                              int(error), int(silent and error), int(silent)]
        # One paid observation. Only calibration receives its own prediction error.
        answer = int(truth[i, r])
        wrong = bool(before[i, r] != answer)
        if split == 0:
            risk.update(z[choice], wrong)
        memory[i].observe(r, answer, active)
        after = np.stack([m.head.w.argmax(-1) for m in memory])
        # Snapshot on complete recent coverage across the last 8 ticks.
        for m in memory:
            if len(m.experiences) >= 8 and max(m.age) < 8 and len({a for a,b in m.experiences[-8:]}) == 8:
                if not np.any((archive == m.head.w).all((1,2))):
                    archive = np.concatenate((archive, m.head.w[None]))
                    extensions.append(m.head.save())
        # Hidden labels below are diagnostic only.
        exact = apply(truth, routes)
        pre = (apply(before, routes) == exact).sum((1,2))
        post = (apply(after, routes) == exact).sum((1,2))
        stale = before != truth
        consistent = ((z[:, 2].reshape(4, 8).sum(1)==0) & stale.any(1))
        scores.append([int(pre.sum()), int(post.sum()), int(wrong), int(consistent.sum()),
                       int(consistent[i] and wrong), int((after == truth).sum()),
                       float(np.sum(((np.clip(z@beta, 0, 1)-stale.ravel())**2)[available]))])
        records.append([choice, round(score, 7), int(before[i,r]), answer, *cues, phases, post.tolist()])
    totals = np.sum(scores, axis=0)
    state = dict(memory=[m.save() for m in memory], extra=extensions)
    comparisons = {k:v.tolist() for k,v in paired.items()} if rule == 'learned' and context == 'hidden' else {}
    if comparisons:
        require(comparisons['learned'][:3] == totals[[1,2,4]].tolist(), 'intervention leak')
    return dict(paired=comparisons, pre=int(totals[0]), post=int(totals[1]), found=int(totals[2]), silent=int(totals[3]),
                silent_found=int(totals[4]), rows=int(totals[5]), brier=round(totals[6]/(ticks*28), 7),
                switches=sum(m.switches for m in memory) if context == 'hidden' else 0,
                added=len(extensions), seal=digest(state), trace=digest(records),
                phases={key:[sum(v for *_,ph,h in records for label,v in zip(ph,h) if label==key),
                             16*sum(ph.count(key) for *_,ph,h in records)]
                        for key in ('stable','jump','return','slow')}), state, records


def experiments(seed, line, count=512):
    routes = routes_of(line)
    actions = probes(routes)
    rng = np.random.default_rng([seed, 1711])
    log = []
    for _ in range(count):
        a = rng.integers(4, size=(3,4))
        a[:,1] = a[:,0]
        b = a.copy()
        op, x = rng.integers(3), rng.integers(4)
        b[op,x] = (b[op,x]+rng.integers(1,4)) % 4
        options, start = [a,b], int(rng.integers(4))
        tasks = [(p,x) for p in routes for x in range(4)]
        candidates = dict(direct=[(j,) for j in range(3)], fixed=[(0,1,2)],
                          original=routes, generated=actions)
        plans = {k:experiment(options, start, paths, tasks) for k,paths in candidates.items()}
        # Each experiment yields its endpoint alone, at a common start.
        real = int(rng.integers(2))
        outputs = [[execute(m,p,x) for p,x in tasks] for m in options]
        row = {}
        for k, path in plans.items():
            idx = None if path is None else int(execute(a, path, start) != execute(options[real], path, start))
            pred = [outputs[idx][j] if idx is not None else (u if u==v else None)
                    for j,(u,v) in enumerate(zip(*outputs))]
            row[k] = [sum(u==v for u,v in zip(pred,outputs[real])), pred.count(None),
                      int(path is not None), len(path or ()), int(idx==1)]
        log.append(row)
    return dict(paths=[list(v) for v in actions], trace=digest(log),
                arms={k:np.sum([r[k] for r in log], axis=0).tolist() for k in log[0]})


def study(seed, line):
    risk = Risk()
    training = run(seed, line, 0, risk, 'random', ticks=512)[0]
    risk = Risk.load(json.loads(encode(risk.save())))
    results = {}
    for split, name in [(1,'permutations'), (2,'duplicates')]:
        arms = {}
        for rule in RULES:
            record, state, log = run(seed, line, split, risk, rule)
            arms[rule] = record
        for mode in ('single','informed'):
            arms[mode] = run(seed, line, split, risk, 'learned', mode)[0]
        require(run(seed, line, split, risk, 'learned', restart=False)[0] == arms['learned'],
                'restart drift')
        results[name] = dict(arms=arms, state=state, log=log)
    return dict(risk=risk.save(), training=training, experiments=experiments(seed, line), **results)
