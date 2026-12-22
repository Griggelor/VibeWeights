"""Private question invention. Separate proposal, confirmation, feedback and exam."""
from collections import Counter
import random
from time import perf_counter

import numpy as np

from host11s import bank, batch, clone, hits
from lineage11r import compare, digest, main, memory_kib, protected, require
from materials11r import rows
from panels11s import WORLDS, assess, classic, teach, tests
from tasks11s import partition, truth
from vibeweights.course11r import inputs
from vibeweights.invent11s import Selector, propose

MODES = ('gain', 'disagree', 'history', 'random', 'external')


def eligible(x):
    return partition(x) == 'train'


def designed(seed, w, history, count=64):
    """Privileged structural comparator. No candidate queries the label function."""
    rng = random.Random(seed)
    used = {x for x, _ in history}
    pairs = []
    for attempts in range(1, count*500+1):
        a = rng.randint(4, 25)
        b = rng.randint(3, a)
        old, step = rng.randint(8, 20), rng.randint(1, 5)
        if w == 'reverse':
            x = (a, b, old, -1, step, rng.randint(3, 25), old)
            other = x[:3]+(1,)+x[4:]
        else:
            sign = 1 if w == 'cap' else -1
            v = old+sign*step
            x = (a, b, old, sign, step, old-sign, old)
            other = x[:5]+(v, old)
        if not eligible(x) or not eligible(other) or x in used or other in used:
            continue
        pairs.append((x, other))
        used.update((x, other))
        if len(pairs) == count:
            return pairs, attempts
    raise RuntimeError('external generator exhausted')


def select(key, w, history, net, models, norm, selector, external=False, banned=()):
    if external:
        pool, attempts = designed(key, w, history)
    else:
        pool, attempts = propose(key, history, lambda x: x not in banned and eligible(x))
    require(len(pool) == 64, 'candidate budget')
    x = inputs([v for p in pool for v in p], norm)
    # The five most recent archived stands and the present learner vote.
    voters = models[-5:]+[net]
    votes = np.stack([m.predict(x).reshape(-1, 2, 2) for m in voters], axis=1)
    ids, features = selector.rank(key+'/rank', pool, votes, history)
    require(len(set(ids)) == 16, 'choice budget')
    choices = [pool[j] for j in ids]
    return choices, features, Counter(attempts=attempts, rejected=attempts-len(pool),
                                      unused=len(pool)-len(ids), inspected=len(pool),
                                      predictions=len(x)*len(voters))


def confirm(selected, w):
    require(all(eligible(x) for pair in selected for x in pair), 'unlicensed example')
    return [(x, truth(x, w)) for pair in selected for x in pair]


def feedback(seed, w, step, norm):
    return batch(rows(f's/{seed}/feedback/{w}/{step}', w, 'probe', 16), norm)


def loss(net, examples):
    x, y = examples
    return float(np.mean((net.predict(x)-y)**2))


def observe(net, history, confirmed, norm):
    data = batch(confirmed, norm)
    right = hits(net, data)
    history.extend((x, not bool(ok)) for (x, y), ok in zip(confirmed, right, strict=True))
    return data


def study(seed, w, mode, models, norm):
    net = clone(models[-1], reset=True)
    selector = Selector('random' if mode == 'external' else mode)
    history, stats, trace = [], Counter(), []
    for step in range(8):
        key = f's/{seed}/{w}/{step}'
        chosen, features, cost = select(key, w, history, net, models, norm, selector,
                                        external=mode == 'external')
        confirmed = confirm(chosen, w)
        stats.update(cost)
        stats.update(paid=len(confirmed),
                     conflicts=sum(y != truth(x, 'classic') for x, y in confirmed),
                     flips=sum(a[1] != b[1] for a, b in zip(confirmed[::2], confirmed[1::2])))
        data = observe(net, history, confirmed, norm)
        previous = clone(net)
        for _ in range(2):
            # One-field changes can matter. No invariance penalty for these pairs.
            teach(net, data, lr=.001, pair=0.)
        check = feedback(seed, w, step, norm)
        gain = loss(previous, check)-loss(net, check)
        selector.feedback(features, gain)
        stats.update(feedback=len(check[0]))
        trace.append(round(gain, 6))
    require(net.step == 16 and len({x for x, _ in history}) == stats['paid'] == 256,
            'unequal teaching budget')
    return net, dict(costs=stats, gains=trace, receipt=digest([x for x, _ in history]))


def run(seed, folder):
    costs, worlds = Counter(), {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        original = [m.state() for m in models]
        old = classic(seed, norm)
        for w in WORLDS:
            checks = tests(seed, w, norm, live.pupil.meanings)
            worlds[w] = {}
            for mode in MODES:
                t = perf_counter()
                net, result = study(seed, w, mode, models, norm)
                costs[mode] += perf_counter()-t
                result.update(assess(net, checks, old))
                worlds[w][mode] = result
        require(original == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, worlds=worlds), costs


def contrasts(rows):
    def total(r, m):
        return sum(r['worlds'][w][m]['conflict'] for w in WORLDS)
    return {'gain-'+m: compare(rows, lambda r: total(r, 'gain')-total(r, m)) for m in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
