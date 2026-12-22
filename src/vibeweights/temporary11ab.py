"""Private, temporary proposals. The original weights and routes are read-only."""
import numpy as np
from .development11ab import apply
from .lesson11ab import question
from .school10 import require


def offer(paths, s, p, x, width, rng=None):
    """Reuse a learned adjustment with a different input, optionally shifting its bounds."""
    columns = [p]
    for path in paths:
        if path['kind'] not in ('patch','feature'):
            continue
        proposal = path.copy()
        if rng is not None:
            shift = rng.uniform(.7,1.4)*rng.choice([-1,1])
            for endpoint in ('low', 'high'):
                if proposal[endpoint] is not None:
                    proposal[endpoint] += float(shift)
        for k in range(p.shape[1]):
            if k != path['source']:
                proposal['source'] = k
                columns.append(apply(proposal, s, x, width))
    return np.column_stack(columns)


def examine(pool, reply, order=None, *, omit=None, saved=None, rounds=6):
    """Choice after each pair of examples. No fitting and no access to exam outcomes."""
    require(rounds in (2,6) and len(pool) > 2*rounds, 'invalid budget')
    blocked = [] if omit is None else [omit]
    if saved is None:
        ids, y, choices = [], [], []
    else:
        ids, y, choices = [list(v) for v in saved]
        require(not blocked and len(set(ids)) == len(ids) == len(y) == 2*len(choices)
                and max(ids) < len(pool) and min(ids) >= 0 and np.isin(y, [0,1]).all(),
                'bad checkpoint')
    def costs():
        if not ids:
            return np.zeros(pool.shape[1])
        return ((pool[ids]-np.asarray(y)[:,None])**2).mean(axis=0)
    while len(choices) < rounds:
        if order is None:
            pair = question(pool, costs(), ids+blocked)
        else:
            pair = [k for k in order if k not in ids+blocked][:2]
        require(len(set(ids+pair+blocked)) == len(ids)+2+len(blocked), 'duplicate question')
        y.extend(reply(pair))
        ids.extend(pair)
        choices.append(int(costs().round(12).argmin()))
    return [ids, y, choices]
