"""Private, append-only lessons. No task IDs or test labels reach the learner."""
import numpy as np
from .development11ab import regions, zone, joint
from .growth11x import logistic
from .lesson11ab import Reader, question
from .novel11z import fit, predict
from .neural11q import Network
from .school10 import require


def basis(x):
    z = x[:, 7:]
    i, j = np.triu_indices(z.shape[1])
    return np.column_stack((np.ones(len(x)), z, z[:, i]*z[:, j]))


def features(x, p):
    return np.column_stack((x, p))


def apply(path, x, p):
    kind = path['kind']
    if kind in ('short', 'long', 'expert'):
        return predict(path['model'], x if kind == 'expert' else features(x, p))
    require(0 <= path['source'] < p.shape[1], 'future input')
    u = p[:, path['source']]
    if kind == 'residual':
        change = Network._sigmoid(basis(x) @ path['weights'])
        return u+(1-2*u)*change
    if kind == 'patch':
        return np.where(zone(x, path) ^ path['complement'], 1-u, u)
    require(kind == 'feature', 'unknown extension')
    return Network._sigmoid(joint(u, zone(x, path)) @ path['weights'])


def extend(x, old, paths):
    p = old
    for path in paths:
        p = np.column_stack((p, apply(path, x, p)))
    return p


def proposals(x, p, templates, shift=None):
    """Offer one further composition per existing source and learned adjustment."""
    specs, blocks = [], [p]
    for template in templates:
        t = template.copy()
        ids = [k for k in range(p.shape[1]) if k != t['source']]
        if shift is not None:
            move = float(shift.choice([-1, 1])*shift.uniform(.7, 1.4))
            for bound in ('low', 'high'):
                if t[bound] is not None:
                    t[bound] += move
        u = p[:, ids]
        mask = zone(x, t)[:, None]
        if t['kind'] == 'patch':
            v = np.where(mask ^ t['complement'], 1-u, u)
        else:
            a, b, c, d = t['weights']
            v = Network._sigmoid(a*u+b*mask+c*u*mask+d)
        blocks.append(v)
        specs.extend(dict(t, source=k) for k in ids)
    return np.column_stack(blocks), specs


def ask(p, risks, reply):
    ids, answers = [], []
    cost = risks.copy()
    for _ in range(6):
        new = question(p, cost, ids)
        ids.extend(new)
        answers.extend(reply(new))
        err = ((p[ids]-np.asarray(answers)[:, None])**2).sum(axis=0)
        cost = (2*risks+err)/(len(ids)+2)
    return int(np.argmin(cost.round(12))), ids, cost


def acquire(p, cost, rng, random):
    # Spend half on exploration and half on currently disputed examples.
    order = rng.permutation(len(p)).tolist()
    if random:
        return order[:96]
    return order[:48]+question(p, cost, order[:48], count=48)


def learn(x, p, y, seed):
    """Fit multiple explanations of the observed errors, including independent MLPs."""
    options = regions(x, p, y, True)
    z = basis(x)
    miss = ((p >= .5) != y[:, None]).astype(float)
    # Screen by normalized cross-moments, then fit a private change predictor.
    score = abs(z.T @ (2*miss-1))/np.maximum(np.linalg.norm(z, axis=0)[:, None], 1.e-9)
    for k in np.argsort(-score.max(axis=0).round(12), kind='stable')[:4]:
        options.append(dict(kind='residual', source=int(k), weights=logistic(z, miss[:, k]).tolist()))
    data = features(x, p)
    first = fit(data, y, seed, True, 32)
    options.extend([dict(kind='short', model=first),
                    dict(kind='long', model=fit(data, y, seed, True, 128, first)),
                    dict(kind='expert', model=fit(x, y, seed, True, 128))])
    return options


def choose_block(mode, index, available, error):
    if not available:
        return False
    if mode == 'fixed':
        return index % 6 == 2
    return mode in ('active', 'random_examples') and (error > .12 or index % 6 == 5)


def lesson(state, mode, seed, index, text, x, old, rules, reply, *, observe=None):
    """Only study inputs arrive here. The callback releases requested labels."""
    require(len(x) == len(old) == 272, 'wrong teaching panel')
    reader = Reader(state['reader'])
    paths = state['paths']
    p = extend(x, old, paths)
    n = p.shape[1]
    prior = reader.risk(None if mode == 'detached' else text, n)
    if mode == 'stock':
        panel, offers = p, []
    else:
        rng = np.random.default_rng([seed, 352, index]) if mode == 'shifted' else None
        panel, offers = proposals(x, p, rules, rng)
    risks = np.pad(prior, (0, len(offers)), constant_values=.5)
    pick, ids, cost = ask(panel[:64], risks, reply)
    # The next 16 answers are independent of the question ordering.
    check = slice(64, 80)
    y = np.asarray(reply(list(range(64, 80))))
    losses = ((panel[check]-y[:, None])**2).mean(axis=0)
    error = float(losses[pick])
    carry = mode in ('carry', 'active', 'fixed', 'random_examples')
    selected = None if pick < n else offers[pick-n]
    addition = None
    if carry and selected is not None and error+.01 < losses[:n].min():
        addition = selected
    block = choose_block(mode, index, state['last'] != index//6, error)
    training_ids = []
    if block:
        state['last'] = index//6
        rng = np.random.default_rng([seed, 353, index])
        training_ids = [80+i for i in acquire(panel[80:240], cost, rng, mode == 'random_examples')]
        examples = np.asarray(reply(training_ids))
        options = learn(x[training_ids], p[training_ids], examples, [seed, index, 354])
        guard = slice(240, 272)
        scores = np.column_stack([apply(v, x[guard], p[guard]) for v in options])
        gy = np.asarray(reply(list(range(240, 272))))
        loss = ((scores-gy[:, None])**2).mean(axis=0)
        i = int(loss.round(12).argmin())
        baseline = float(((panel[guard, pick]-gy)**2).mean())
        if loss[i]+.005 < baseline:
            addition = selected = options[i]
    if addition is not None:
        paths.append(addition)
        p = np.column_stack((p, apply(addition, x, p)))
    if mode != 'detached':
        reader.learn(text, p[check], y)
        state['reader'] = reader.state()
    if observe is not None:
        # Only paid verification rows. An observer cannot mutate the learner's inputs.
        observe(p[check].copy(), y.copy(), p[guard].copy() if block else None,
                gy.copy() if block else None)
    return dict(pre=int(np.argmin(prior.round(12))), pick=pick, n=n, offers=len(offers),
                queries=ids, train=training_ids, block=block, error=round(error, 8),
                selected=selected, added=addition is not None)

