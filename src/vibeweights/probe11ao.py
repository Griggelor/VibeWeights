"""Frozen diagnostics for novel classes; no network parameters are fitted here.

For each view, ridge fits a new six-way linear reader to the first three
support examples per class. Retrieval finds the closest *other* test example
in the same task, without using labels until the hit is scored. Cross maps
sensor 1 to 2 and sensor 2 to 1 with a ridge regression fitted to support
examples paired by class and within-class order. The mapped test example is
classified by the nearest target-sensor support class centroid. Cross entries
are indexed by source task; task 0 has no sensor counterpart and is zero.
All distances are squared Euclidean. Ridge uses an unpenalized intercept and
fixed penalty 1. No test labels participate in any fitting or search.
"""
import numpy as np


def _ridge(x, y, exam):
    """Dual ridge keeps the solve bounded by the 18 support examples."""
    mean_x = x.mean(axis=0)
    mean_y = y.mean(axis=0)
    centered = x - mean_x
    coef = np.linalg.solve(centered @ centered.T + np.eye(len(x)), y - mean_y)
    return (exam - mean_x) @ centered.T @ coef + mean_y


def _distance(a, b):
    return np.maximum(0., (a*a).sum(axis=1)[:, None] +
                      (b*b).sum(axis=1)[None, :] - 2*a @ b.T)


def probe(net, support, test):
    """Return JSON-ready hit counts for hidden, output, and raw representations.

    Inputs are three (features, labels) pairs per split; each support class
    needs at least three examples. Sensor support pairs must have corresponding
    within-class order, as in material11an.material(1). The caller must pass
    the held-out feedback and test splits, not the original training split.
    """
    if len(support) != 3 or len(test) != 3:
        raise ValueError('expected three tasks per split')
    indexes = []
    for x, y in support:
        y = np.asarray(y)
        if len(x) != len(y):
            raise ValueError('support lengths differ')
        groups = [np.flatnonzero(y == k)[:3] for k in range(6)]
        if any(len(g) != 3 for g in groups):
            raise ValueError('need three support examples per class')
        indexes.append(np.concatenate(groups))
    for x, y in test:
        if len(x) != len(y) or len(y) < 2:
            raise ValueError('invalid test lengths')

    representations = {}
    for name in ('hidden', 'output', 'raw'):
        def extract(c, x):
            if name == 'hidden':
                return np.asarray(net.forward(c, x)[0], dtype=float)
            if name == 'output':
                return np.asarray(net.scores(c, x), dtype=float)
            return np.asarray(x, dtype=float)
        train = [extract(c, np.asarray(item[0])[indexes[c]])
                 for c, item in enumerate(support)]
        exam = [extract(c, np.asarray(item[0])) for c, item in enumerate(test)]
        labels = np.repeat(np.arange(6), 3)
        ridge, retrieval = [], []
        for c in range(3):
            prediction = _ridge(train[c], np.eye(6)[labels], exam[c]).argmax(axis=1)
            distances = _distance(exam[c], exam[c])
            np.fill_diagonal(distances, np.inf)
            neighbor = distances.argmin(axis=1)
            truth = np.asarray(test[c][1])
            ridge.append(int(np.count_nonzero(prediction == truth)))
            retrieval.append(int(np.count_nonzero(truth[neighbor] == truth)))
        cross = [0, 0, 0]
        for source, target in ((1, 2), (2, 1)):
            mapped = _ridge(train[source], train[target], exam[source])
            centroids = train[target].reshape(6, 3, -1).mean(axis=1)
            prediction = _distance(mapped, centroids).argmin(axis=1)
            cross[source] = int(np.count_nonzero(prediction == np.asarray(test[source][1])))
        representations[name] = dict(ridge=ridge, retrieval=retrieval, cross=cross)
    return representations
