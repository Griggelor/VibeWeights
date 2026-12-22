"""Private student with optional training signals and a foldable input map."""
from copy import deepcopy
import numpy as np

from .neural11q import Network
from .school10 import require


def invariant(a, b):
    """Estimate a nuisance direction from corresponding training pairs."""
    d = np.asarray(b, float)-np.asarray(a, float)
    require(d.ndim == 2 and len(d) > 0 and np.isfinite(d).all(), 'bad intervention')
    u = d[np.argmax(np.sum(d*d, axis=1))]
    require(u @ u > 0, 'missing variation')
    unit = u / np.max(np.abs(u))
    return np.eye(len(unit))-np.outer(unit, unit)/(unit @ unit), unit


def normalize(x, matrix):
    values = x @ matrix
    scales = np.maximum(1.e-6, values.std(axis=0))
    return matrix / scales, -values.mean(axis=0)/scales


def fold(net, mapping):
    """Export a standalone predictor. The network consumes only raw inputs."""
    mat, offset = mapping
    out = Network(net.n_inputs, net.n_aux, 0, net.width)
    out.params = deepcopy(net.params)
    out.params['w1'] = mat @ net.params['w1']
    out.params['b1'] += offset @ net.params['w1']
    return out


def update(net, x, y, signals, mode):
    """Mask unavailable signals by stopping their squared-error gradients."""
    require(mode in ('binary', 'own', 'values', 'both'), 'unknown supervision')
    targets = net.auxiliary(x)
    targets[:, 0] = signals[:, 0]
    if mode in ('both', 'values'):
        targets[:, 1:3] = signals[:, 1:3]
    if mode in ('both', 'own'):
        targets[:, 3] = signals[:, 3]
    net.train(x, y, targets, strength=1., lr=.006)


def intervention(net, train_x, seed):
    """Remove a single edge selected by training activation times magnitude."""
    h1 = net._forward(train_x)[0]
    score = np.sqrt((h1*h1).mean(axis=0))[:, None]*np.abs(net.params['w2'])
    top = int(np.argmax(score))
    alt = int(np.random.default_rng(seed).integers(score.size-1))
    alt += int(alt >= top)
    def cut(index):
        child = deepcopy(net)
        child.params['w2'].flat[index] = 0.
        return child
    return (cut(top), top), (cut(alt), alt)


def new_readout(net, x, y):
    """Only the new output map learns. Hidden layers remain frozen."""
    h = net._forward(x)[1]
    z = np.column_stack((h, np.ones(len(h))))
    return np.linalg.solve(z.T @ z + .1*np.eye(z.shape[1]), z.T @ (2*y-1))


def apply_readout(net, x, weights):
    h = net._forward(x)[1]
    return np.column_stack((h, np.ones(len(h)))) @ weights >= 0
