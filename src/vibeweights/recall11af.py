"""Private, expandable word-pair regressors trained on paid verification rows."""
import numpy as np
from .lesson11ab import Reader, tokens
from .school10 import require


def observe(rows, prompt, outputs, y):
    """Online discounted least squares for the mean Brier loss of each output."""
    key = tokens(prompt)[2]
    p, y = np.asarray(outputs), np.asarray(y)
    require(p.ndim == 2 and len(p) > 0 and y.shape == (len(p),) and np.isin(y, [0, 1]).all()
            and np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all(), 'bad evidence')
    n = p.shape[1]
    row = rows.get(key, dict(mass=[], error=[], seen=0))
    require(len(row['mass']) == len(row['error']) <= n, 'invalid route lineage')
    def prior(field):
        return .5*np.pad(np.asarray(row[field], float), (0, n-len(row[field])))
    mass = prior('mass')+len(p)
    error = prior('error')+((p-y[:, None])**2).sum(axis=0)
    rows[key] = dict(mass=mass.tolist(), error=error.tolist(), seen=row['seen']+len(p))


def estimate(row, n):
    m, e = np.asarray(row['mass']), np.asarray(row['error'])
    require(m.shape == e.shape and m.ndim == 1 and len(m) <= n and np.isfinite(m).all()
            and (m > 0).all() and (e >= 0).all() and (e <= m).all(), 'bad loss record')
    # Four neutral observations per route. No evidence yet for later additions.
    return np.pad((1+e)/(4+m), (0, n-len(m)), constant_values=.25)


def hypotheses(rows, reader, prompt, n):
    """Complete cues compete by estimated loss. Partial cues retain multiple readings."""
    a, b, key = tokens(prompt)
    if key in rows:
        return estimate(rows[key], n)[None, :]
    if key not in reader.rows:
        matches = [estimate(rows[k], n) for k in sorted(rows) if {a, b}.intersection(k.split())]
        if matches:
            return np.stack(matches)
    return reader.risk(prompt, n)[None, :]


def pick(loss):
    return int(np.argmin(loss.round(12)))


def consult(cost, pool, reply, strategy, seed):
    """Actively disambiguate contexts. No test cases or persistent update."""
    require(pool.shape == (64, cost.shape[1]) and strategy in ('active', 'fixed', 'random'),
            'bad question pool')
    # Include every route in the prior, weighting each possible interpretation equally.
    weights = np.exp(-48*(cost-cost.min(axis=1, keepdims=True)))
    weights = (weights/weights.sum(axis=1, keepdims=True)).mean(axis=0)
    order = np.random.default_rng(seed).permutation(64).tolist() if strategy == 'random' else list(range(64))
    paid = []
    for j in (0, 2):
        if strategy == 'active':
            variance = (pool*pool) @ weights-(pool @ weights)**2
            variance[paid] = -1
            ids = np.argsort(-variance.round(12), kind='stable')[:2].tolist()
        else:
            ids = order[j:j+2]
        answers = np.asarray(reply(ids))
        require(answers.shape == (2,) and np.isin(answers, [0, 1]).all(), 'bad replies')
        paid.extend(ids)
        weights *= np.exp(-3*((pool[ids]-answers[:, None])**2).sum(axis=0))
        weights /= weights.sum()
    i = pick(-weights)
    return i, paid, bool(weights[i] < .35)
