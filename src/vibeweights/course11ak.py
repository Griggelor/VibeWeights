"""Paired replay and measured progress. Exams are absent from this module."""
import numpy as np
from .course11ai import require
from .course11aj import Network, SLOTS

MODES = ('private', 'shared', 'error', 'gain', 'open')


class Pupil(Network):
    def __init__(self, mode, seed):
        require(mode in MODES, 'unknown allocation')
        super().__init__('private', seed)
        self.mode = mode
        if mode == 'open':
            # Additional independent reserve. The first 96 rows match exactly.
            extra = Network('private', seed + 1000000)
            for k in ('p', 'm', 'v', 't'):
                setattr(self, k, np.vstack((getattr(self, k), getattr(extra, k)[:48])))
        self.owner = np.arange(len(self.p)) % 3
        if mode in ('gain', 'error', 'open'):
            self.owner[48:] = -1
        self.loss = np.zeros(3)

    def allocate(self):
        if self.mode in ('gain', 'error', 'open'):
            ids = np.flatnonzero(self.owner < 0)[:6 if self.mode == 'open' else 3]
            self.owner[ids] = self.loss.argmax()
        self.loss[:] = 0

    def scores(self, c, x):
        p = self.forward(c, x)[1][:, :6]
        return p / p.sum(axis=1, keepdims=True)

    def error(self, c, monitor):
        x, y = monitor
        return float(-np.log(np.maximum(1e-12, self.scores(c, x)[np.arange(len(x)), y])).mean())


def schedule(seed, train):
    rng = np.random.default_rng(seed)
    return [[a.tolist() for a in np.array_split(rng.permutation(len(y)), 64)] for x, y in train]


def withdraw(plan, train, sources):
    """Withdraw every sibling in the first person/activity family, not just one window."""
    keep = np.array([s != sources[0] for s in sources])
    require(1 < (~keep).sum() < len(keep), 'missing siblings')
    remaining = list(plan)
    remaining[1] = [[i for i in row if keep[i]] for row in plan[1]]
    mapping = keep.cumsum() - 1
    reindexed = list(plan)
    reindexed[1] = [[int(mapping[i]) for i in row] for row in remaining[1]]
    reduced = list(train)
    reduced[1] = tuple(a[keep] for a in train[1])
    return remaining, reindexed, reduced, int((~keep).sum())


def teach(mode, seed, train, monitor, plan, restart=False):
    net = Pupil(mode, seed)
    memory = [[], [], []]
    steps = exposures = work = 0
    trace = []
    for r in range(96):
        for c, (x, y) in enumerate(train):
            if r >= 64 and c == 1:
                continue
            if r < 64:
                memory[c].extend(plan[c][r])
            if not memory[c]:
                continue
            before = net.error(c, monitor[c])
            rng = np.random.default_rng([seed, c, r])
            for _ in range(8):
                ix = rng.choice(memory[c], min(64, len(memory[c])), replace=False)
                net.update(c, x[ix], y[ix])
                steps += 1
                exposures += len(ix)
                work += len(ix)*len(net.active(c))
            after = net.error(c, monitor[c])
            net.loss[c] += before-after if mode in ('open', 'gain') else after
        if r < 64 and (r+1) % 4 == 0:
            net.allocate()
            trace.append([len(net.active(c)) for c in range(3)])
        if restart and r in (26, 73):
            net = Pupil.load(net.save())
        if r == 63:
            checkpoint = Pupil.load(net.save())
    require(len(net.p) >= SLOTS and (net.owner >= 0).all(), 'allocation incomplete')
    return (checkpoint, net), dict(parameters=net.p.size, steps=steps, exposures=exposures,
                                  active_row_visits=work, allocation=trace)


def observe(net, data):
    return [net.scores(c, x) for c, (x, _) in enumerate(data)]
