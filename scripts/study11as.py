"""Separated method induction, teacher-off transfer and private replay controls."""
import json
import numpy as np
from life11as import (play, SEEDS, assess, grade, labels, probabilities, encode, digest, require,
                      Head, softmax, AR)
from vibeweights.method11as import Method
from vibeweights.dream11as import Pool

PATHS = ((1, 0, 1), (2, 0), (2, 1, 0, 2), (0, 2, 2, 1, 0))


def follow(ops, start, order):
    for slot in order:
        start = int(ops[slot, start].argmax())
    return start


def examples(seed, index, split):
    rng = np.random.default_rng([seed, index, 1311, split])
    n = 5 if split == 0 else 7
    for _ in range(48 if not split else 128):
        if not split:
            maps = [rng.permutation(n) for _ in range(3)]
        else:
            maps = rng.integers(n, size=(3, n))
            maps[:, 1] = maps[:, 0]  # held-out non-bijective operations
        ops = np.eye(n)[np.asarray(maps)]
        x = int(rng.integers(n))
        yield ops, x, follow(ops, x, PATHS[index])


def examine(net, seed, index, split):
    hits = np.zeros(5, int)
    predictions = []
    rng = np.random.default_rng([seed, index, 731, split])
    for ops, x, expected in examples(seed, index, split):
        # New names and shuffled role order. The dictionary decoder is supplied.
        keys = ['violet', 'saffron', 'jade']
        perm = rng.permutation(7)
        renamed = {keys[j]: ops[j][perm][:, perm] for j in rng.permutation(3)}
        other = np.stack([renamed[k] for k in keys])
        decoded = perm[net.distribution(other, int(np.argsort(perm)[x])).argmax()]
        learned = int(net.distribution(ops, x).argmax())
        guesses = [learned, int(decoded), follow(ops, x, (0, 1, 2)),
                   follow(ops, x, PATHS[index][::-1]), follow(ops, x, PATHS[index])]
        predictions.append(guesses)
        hits += np.asarray(guesses) == expected
    return dict(correct=hits.tolist(), seal=digest(predictions))


def methods(seed):
    models, results = [], []
    for index in range(len(PATHS)):
        net = Method(seed+index).fit(examples(seed, index, 0))
        models.append(net.save())
        results.append(dict(path=list(net.path()), weights=json.loads(net.save())['weights'],
                            training=sum(int(net.distribution(a, x).argmax()) == y
                                         for a, x, y in examples(seed, index, 0))))
    return models, results


def validate_methods(seed, models, results):
    for index, saved in enumerate(models):
        net = Method.load(saved)
        results[index]['test'] = examine(net, seed, index, 1)
        results[index]['later'] = examine(net, seed, index, 2)
        require(saved == net.save(), 'method state drift')
    return results


def score(pool, lo, hi):
    p = probabilities(pool.weights()[lo:hi])
    gold = labels(range(lo, hi), True)
    conf = p.max(-1) >= .9
    hit = p.argmax(-1) == gold
    return [int(hit.sum()), int((conf & hit).sum()), int((conf & ~hit).sum()),
            int((~conf).sum()), round(float(np.square(p-np.eye(4)[gold]).sum(-1).mean()), 8)]


def sleep(seed, run):
    # The only input to rehearsal is the set of latest confirmed transitions.
    teachers = softmax(np.array(list(run['library'].values()))).reshape(48, 2, 4, 4)
    student = Pool(seed)
    student.expand(24)
    student.practice(0, teachers[:24], 45, 'replay')
    frozen = student.save()
    arms = {}
    for mode in ('skip', 'dream', 'swap', 'replay'):
        current = Pool.load(json.loads(encode(frozen)))
        presentations = 0 if mode == 'skip' else current.practice(0, teachers[:24], 55, mode)
        before = score(current, 0, 24)
        current = Pool.load(json.loads(encode(current.save())))
        current.expand(24)
        later = current.practice(24, teachers[24:], 45, 'replay')
        arms[mode] = dict(presentations=presentations, later=later, before=before,
                          old=score(current, 0, 24), new=score(current, 24, 48),
                          seal=digest(current.save()))
    require(frozen == student.save(), 'dream overwrote checkpoint')
    return dict(arms=arms, checkpoint=digest(frozen), size=[24*12+12*32, 48*12+12*32])


def study(seed, guest, restart=True):
    earlier = json.loads((AR/'transfer.json').read_text())['states']['4']
    protected = digest(earlier)
    models, results = methods(seed)
    # All methods are sealed before the long sequence of private experiences.
    # No learner receives test scores. All four get a genuinely later fresh panel.
    first = [examine(Method.load(s), seed, i, 1) for i, s in enumerate(models)]
    run = play(seed, guest, resume=restart)
    prior = digest(list(run['library'].values()))
    consolidation = sleep(seed, run)
    metrics = assess(run)
    require(metrics['library'] == prior and digest(earlier) == protected, 'lost specialist')
    validation = validate_methods(seed, models, results)
    require(first == [r['test'] for r in validation], 'changed operator after delay')
    return dict(seed=seed, previous=protected, methods=validation, sleep=consolidation,
                life=metrics), run


def deploy(metrics, run):
    return dict(methods=[dict(weights=m['weights']) for m in metrics['methods']],
                heads=list(run['library'].values()))


def crosscheck(state):
    """Additional diagnosis. Test learned methods on the pupil's own imperfect rules."""
    import subprocess
    import sys
    from pathlib import Path
    from itertools import product
    from life11as import target
    cues = list(product(range(4), range(48), range(4)))
    res = subprocess.run([sys.executable, str(Path(__file__).with_name('apply11as.py'))],
                         input=json.dumps([state, cues]), text=True, capture_output=True, check=True)
    predictions = json.loads(res.stdout)
    scores = np.zeros((4, 4), dtype=int)
    for (index, i, x), pred in zip(cues, predictions, strict=True):
        maps = np.concatenate([target(i, True), target((i+1) % 48, True)[:4]]).reshape(3, 4)
        ops = np.eye(4)[maps]
        y = follow(ops, x, PATHS[index])
        scores[index, 2 if pred is None else int(pred != y)] += 1
        exact = Method.load(json.dumps(state['methods'][index]))
        scores[index, 3] += int(exact.distribution(ops, x).argmax() == y)
    return dict(counts=scores.tolist(), predictions=digest(predictions))
