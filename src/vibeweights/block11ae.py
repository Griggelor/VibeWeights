"""Laboratory copy of one PT11AC active block. No exam or task identifier."""
import numpy as np
from .learning11ac import (Reader, extend, proposals, ask, acquire, learn, apply,
                           basis, logistic, require)

INDEX = 6005


def expand(options, x, p, y):
    """Continue the original shortlist without changing existing tie priority."""
    z = basis(x)
    miss = ((p >= .5) != y[:, None]).astype(float)
    score = abs(z.T @ (2*miss-1))/np.maximum(np.linalg.norm(z, axis=0)[:, None], 1.e-9)
    ranked = np.argsort(-score.max(axis=0).round(12), kind='stable').tolist()
    require(ranked[:4] == [s['source'] for s in options if s['kind'] == 'residual'],
            'different screening')
    return [dict(kind='residual', source=k, weights=logistic(z, miss[:, k]).tolist())
            for k in ranked[4:16]]


def study(state, seed, text, x, old, rules, reply, mode='active', extra=None, *, index=INDEX):
    """Pay 12+16+96+32. An optional proposal factory sees only the 96 study rows."""
    require(mode in ('active', 'fixed96', 'fixed') and len(x) == len(old) == 272
            and state['last'] != index//6, 'invalid block')
    reader = Reader(state['reader'])
    p = extend(x, old, state['paths'])
    n = p.shape[1]
    prior = reader.risk(text, n)
    panel, offers = proposals(x, p, rules)
    risks = np.pad(prior, (0, len(offers)), constant_values=.5)
    if mode == 'fixed':
        ids = list(range(12))
        answers = np.asarray(reply(ids))
        cost = (2*risks+((panel[ids]-answers[:, None])**2).sum(axis=0))/14
        pick = int(cost.round(12).argmin())
    else:
        pick, ids, cost = ask(panel[:64], risks, reply)
    y = np.asarray(reply(list(range(64, 80))))
    losses = ((panel[64:80]-y[:, None])**2).mean(axis=0)
    link = None if pick < n else offers[pick-n]
    carry = link is not None and losses[pick]+.01 < losses[:n].min()
    rng = np.random.default_rng([seed, 353, index])
    train = ([80+i for i in acquire(panel[80:240], cost, rng, False)]
             if mode == 'active' else list(range(80, 176)))
    target = np.asarray(reply(train))
    tx, tp = x[train], p[train]
    options = learn(tx, tp, target, [seed, index, 354])
    width = len(options)
    if extra:
        options.extend(extra(options, tx, tp, target))

    def matrix(a, b):
        return np.column_stack([apply(v, a, b) for v in options])

    fitted = ((matrix(tx, tp)-target[:, None])**2).mean(axis=0)
    probe = matrix(x[240:], p[240:])
    gy = np.asarray(reply(list(range(240, 272))))
    loss = ((probe-gy[:, None])**2).mean(axis=0)
    baseline = float(((panel[240:, pick]-gy)**2).mean())

    def decision(size):
        i = int(loss[:size].round(12).argmin())
        return i if loss[i]+.005 < baseline else -1

    choice = decision(len(options))
    added = options[choice] if choice >= 0 else link if carry else None
    check = p[64:80]
    if added is not None:
        check = np.column_stack((check, apply(added, x, p)[64:80]))
    reader.learn(text, check, y)
    after = dict(reader=reader.state(), paths=state['paths']+([added] if added else []),
                 last=index//6)
    return after, dict(pre=int(prior.round(12).argmin()), pick=pick, n=n, offers=len(offers),
                       queries=ids, train=train, carry=bool(carry), link=link, options=options,
                       errors=int(((panel[64:80, pick] >= .5) != y).sum()),
                       fit=int(fitted.round(12).argmin()), choice=choice, width=width,
                       original=decision(width))
