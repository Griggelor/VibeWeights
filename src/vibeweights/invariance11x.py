"""Private hypotheses about input shifts, tested before they influence learning."""
import itertools
import numpy as np

from .method11w import normalize, fold
from .neural11q import Network


def candidates(x):
    """Rank all nonempty binary masks by the raw-coordinate location pattern.

    Binary-valued columns cannot be shifted while retaining their observed domain.
    No outcomes or paired examples enter this proposal.
    """
    x = np.asarray(x, dtype=float)
    means = x.mean(axis=0)
    allowed = np.array([len(np.unique(x[:, i])) > 2 for i in range(x.shape[1])])
    center = np.median(means[allowed])
    masks = []
    for bits in itertools.product((0., 1.), repeat=x.shape[1]):
        u = np.asarray(bits)
        if not u.any() or np.any((u != 0) & ~allowed):
            continue
        # Favor jointly located coordinates and penalize excluding such coordinates.
        cost = np.sum(u * np.abs(means-center)) + np.sum((1-u)*allowed*np.maximum(0, 3-np.abs(means-center)))
        masks.append((float(cost), tuple(bits)))
    return [np.array(bits) for _, bits in sorted(masks)]


def projection(direction):
    u = np.asarray(direction, float)
    return np.eye(len(u)) - np.outer(u, u)/(u @ u)


def register(net, x, direction, mapping, count):
    """Choose and record all interventions and predictions before replies."""
    z = x @ mapping[0] + mapping[1]
    p = net.predict(z)
    order = np.argsort(np.abs(p[:, 0]-.5), kind='stable')[:count]
    changed = x[order] + 5 * direction
    predictions = net.predict(changed @ mapping[0]+mapping[1]) >= .5
    return order, changed, (p[order] >= .5), predictions


def train(seed, x, y, matrix, schedule, stop, checkpoint=None):
    mapping = normalize(x, matrix)
    z = x @ mapping[0] + mapping[1]
    net = Network(7, 1, seed, width=24) if checkpoint is None else Network.restore(checkpoint)
    for ids in schedule[net.step:stop]:
        net.train(z[ids], y[ids], np.zeros((len(ids), 1)), lr=.006)
    return net, fold(net, mapping), mapping
