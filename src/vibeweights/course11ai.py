"""Paired curricula, same inputs, initial parameters, replay draws and teaching budget."""
import json
import numpy as np
from .learning11ah import Pupil
from .perception11ag import LocalHead

SUBJECTS = ('flower', 'film')
# Neither grouping is a target of the naming lessons or the earlier AH pair rule.
BITS = {'flower': (1, 0, 0, 1, 0), 'film': (1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0)}
BUDGETS = (4, 8, 16, 32)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pack(a):
    x = np.asarray(a, float)
    z = (x-x.mean(1, keepdims=True))/np.maximum(.01, x.std(1, keepdims=True))
    return np.pad(np.clip(z, -4., 4.), ((0, 0), (0, 512-x.shape[1])))


def same(a, b):
    return (a.step == b.step and a.rng.bit_generator.state == b.rng.bit_generator.state
            and all(np.array_equal(x, y) for x, y in zip(
                a.params+a.m+a.v+[a.x, a.y], b.params+b.m+b.v+[b.x, b.y])))


def lessons(seed, train):
    rng = np.random.default_rng(seed)
    plan = {c:[a.tolist() for a in np.array_split(rng.permutation(len(train[c][0])), 64)] for c in SUBJECTS}
    require(all(all(steps) for steps in plan.values()), 'not enough evidence')
    return plan


def withdraw(plan, sources, key):
    updated = json.loads(json.dumps(plan))
    removed = [i for i, source in enumerate(sources) if source == key]
    require(len(removed) >= 2, 'missing linked observations')
    updated['film'] = [[i for i in batch if i not in removed] for batch in updated['film']]
    return updated, removed


def predict(head, subject, x):
    return head.scores(x)[:, :len(BITS[subject])].argmax(1)


def teach(seed, train, plan, test=None, *, shared=False, block=False, restart=False):
    a, b = SUBJECTS
    sequence = [a]*32+[b]*64+[a]*32 if block else [a, b]*64
    heads = {a:Pupil(seed), b:Pupil(seed)}
    if shared:
        heads[b] = heads[a]
    memory = {c:(np.empty((0, 512)), np.empty((0, 11))) for c in SUBJECTS}
    index = {c:0 for c in SUBJECTS}
    curve, checks = [], 0
    for turn, c in enumerate(sequence, 1):
        other = b if c == a else a
        j = index[c]
        index[c] += 1
        ids = plan[c][j]
        h = heads[c]
        watch = not shared and test and heads[other].step
        if watch:
            before = heads[other].scores(test[other][0])
        if ids:
            x, y = train[c]
            if h.step:
                h.x, h.y = memory[c]
                if j == 0:
                    # Match the RNG just after initialization of the separate head.
                    template = Pupil(seed)
                    template.learn(x[ids[:1]], np.eye(11)[y[ids[:1]]], steps=0)
                    h.rng = template.rng
                else:
                    h.rng = np.random.default_rng([seed, int(c == b), j])
            h.learn(x[ids], np.eye(11)[y[ids]], steps=8)
            memory[c] = h.x, h.y
        if watch:
            require(np.array_equal(before, heads[other].scores(test[other][0])), 'inactive drift')
            checks += len(before)
        if restart and turn == 64:
            # Persist both replay buffers, including the inactive one for a shared pupil.
            import io
            buf = io.BytesIO()
            np.savez(buf, **{c+str(i):v for c in SUBJECTS for i, v in enumerate(memory[c])})
            with np.load(io.BytesIO(buf.getvalue()), allow_pickle=False) as rec:
                memory = {c:tuple(rec[c+str(i)] for i in (0, 1)) for c in SUBJECTS}
            for k in ([a] if shared else SUBJECTS):
                copy = Pupil.load(heads[k].save())
                require(same(heads[k], copy), 'snapshot drift')
                heads[k] = copy
            if shared:
                heads[b] = heads[a]
        if test and turn in (2, 16, 32, 64, 96, 128):
            curve.append([turn]+[int((predict(heads[k], k, test[k][0]) == test[k][1]).sum())
                                 if index[k] else None for k in SUBJECTS])
    return heads, dict(curve=curve, unchanged=checks, steps=sum(h.step for h in set(heads.values())))


def transfer(seed, heads, shuffled, cal, test):
    measurements = {}
    for c in SUBJECTS:
        x, y = cal[c]
        v, labels = test[c]
        ids = np.random.default_rng(seed+77).permutation(len(y))
        groups = np.asarray(BITS[c])
        truth = groups[labels]
        scores = {}
        for name, f in [('raw', lambda z:z), ('named', heads[c].scores), ('shuffled', shuffled[c].scores)]:
            obs, exam = f(x), f(v)
            scores[name] = []
            for n in BUDGETS:
                subset = ids[:n]
                probe = LocalHead().fit(obs[subset], np.eye(2)[groups[y[subset]]])
                scores[name].append(int((probe.scores(exam).argmax(1) == truth).sum()))
        measurements[c] = scores
    return measurements
