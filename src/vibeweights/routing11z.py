"""Private online scoring of arbitrary candidate sets, independent of subject names."""
import numpy as np
from .school10 import require


def describe(p, y):
    p, y = np.asarray(p, float), np.asarray(y, float)
    require(p.ndim == 2 and min(p.shape) >= 1 and np.isfinite(p).all()
            and np.all((0 <= p) & (p <= 1)) and y.shape == (len(p),)
            and np.isin(y, [0, 1]).all(), 'invalid observations')
    error = abs(p-y[:, None])
    brier = (error**2).mean(axis=0)
    wrong = ((p >= .5) != y[:, None]).mean(axis=0)
    uncertainty = p*(1-p)
    distance = abs(p-np.median(p, axis=1, keepdims=True))
    values = np.column_stack((brier, wrong, error.mean(axis=0), error.max(axis=0),
                              uncertainty.mean(axis=0), distance.mean(axis=0),
                              p.std(axis=0), p.mean(axis=0),
                              (error*distance).mean(axis=0), (error*uncertainty).mean(axis=0)))
    return values


class Scorer:
    """One tanh network shared over rows. Learn a residual on top of squared error."""
    def __init__(self, seed, saved=None):
        self.w = np.random.default_rng(seed).normal(0, .35, (10, 12))
        self.b = np.zeros(12)
        self.v = np.zeros(12)
        if saved is not None:
            require(len(saved) == 3, 'wrong router checkpoint')
            for target, source in zip((self.w, self.b, self.v), saved):
                data = np.asarray(source, float)
                require(data.shape == target.shape and np.isfinite(data).all(), 'bad router state')
                target[:] = data

    def state(self):
        return [v.tolist() for v in (self.w, self.b, self.v)]

    def hidden(self, x):
        return np.tanh(x @ self.w+self.b)

    def score(self, x):
        return x[:, 0]+self.hidden(x) @ self.v

    def teach(self, x, target, lr=.08):
        # Targets are later visible error rates. Only relative utility matters.
        target = np.asarray(target)
        require(target.shape == (len(x),) and np.isfinite(target).all()
                and np.all((target >= 0) & (target <= 1)), 'bad feedback')
        h = self.hidden(x)
        delta = self.score(x)-target
        grad = (delta-delta.mean())/len(x)
        dh = grad[:, None]*self.v*(1-h*h)
        self.v -= lr*(h.T @ grad)
        self.w -= lr*(x.T @ dh)
        self.b -= lr*dh.sum(axis=0)


def pick(scores, previous, margin=.015):
    require(0 <= previous < len(scores) and margin >= 0, 'unavailable path')
    best = int(np.argmin(scores))
    return best if scores[best]+margin < scores[previous] else previous


def first_questions(p):
    """Split four competitors and seek four near-boundary points of agreement."""
    spread = np.ptp(p, axis=1)
    ids = np.argsort(-spread, kind='stable')[:4].tolist()
    agree = np.all((p >= .5) == (p[:, :1] >= .5), axis=1)
    order = np.argsort(abs(p-.5).mean(axis=1)+(~agree), kind='stable')
    ids.extend([int(i) for i in order if i not in ids][:4])
    require(len(set(ids)) == 8, 'incomplete first inquiry')
    return ids


def follow_up(p, ids, costs):
    """Test the tentative choice against its strongest alternatives."""
    require(len(p) >= 12 and len(costs) == p.shape[1] >= 2, 'missing follow-up offers')
    first = int(np.argmin(costs))
    difference = abs(p[:, first:first+1]-p)
    priority = np.max(difference*np.exp(-6*(costs-costs[first])), axis=1)
    priority[ids] = -1
    return first, np.argsort(-priority, kind='stable')[:4].tolist()


def drill(mode, step, history, count):
    """Select a visible lesson and one operation. Exam outcomes are never stored."""
    if mode == 'none':
        return []
    require(mode in ('route', 'apply', 'joint', 'cyclic', 'late', 'diagnose'), 'drill mode')
    n = 4*int(step % 4 == 3) if mode == 'cyclic' else 4*int(step >= 60) if mode == 'late' else 1
    if not history:
        return []
    jobs = []
    for i in range(count, count+n):
        if mode == 'diagnose':
            # Prioritize large unresolved errors. Discount repeated study of the same lesson.
            k = max(range(len(history)), key=lambda j: (
                history[j]['loss']/(1+history[j]['visits']), j))
            r = history[k]
            gap, residual = r['loss']-r['best'], r['best']
            if gap and residual:
                op = 'route' if r['visits'] % 2 == 0 else 'apply'
            else:
                op = 'route' if gap else 'apply'
        else:
            k = (i//2) % len(history)
            op = mode if mode in ('route', 'apply') else ('route' if i % 2 == 0 else 'apply')
        history[k]['visits'] += 1
        jobs.append((k, op))
    return jobs
