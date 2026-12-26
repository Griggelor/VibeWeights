"""Interventions on a single shared AY-style predictor, independent of task labels."""
import numpy as np


def ranking(recall, supplied, readout, seed):
    """Compare object dependence to responsiveness to a supplied value per unit.

    First two axes are object and condition, with a choice axis for supplied
    values. Only training activations are used, never a desired answer.
    """
    if (recall.ndim != 3 or supplied.ndim != 4 or supplied.shape[:2] != recall.shape[:2]
            or supplied.shape[-1] != recall.shape[-1] or readout.ndim != 2
            or len(readout) != recall.shape[-1] or min(recall.shape) < 1
            or len(recall) < 2 or supplied.shape[2] < 2 or readout.shape[1] < 2
            or any(t.dtype.kind != 'f' or not np.isfinite(t).all()
                   for t in (recall, supplied, readout))):
        raise ValueError('incompatible training traces')
    stored = recall.var(axis=0).mean(axis=0)
    explicit = supplied.var(axis=2).mean(axis=(0, 1))
    preference = (stored - explicit) / (stored + explicit + 1e-12)
    strength = np.linalg.norm(readout - readout.mean(1, keepdims=True), axis=1)
    loud = np.mean(recall**2, axis=(0, 1))
    orders = {name: np.argsort(-value, kind='stable') for name, value in
              [('recall', preference), ('reverse', -preference),
               ('weight', strength), ('activity', loud)]}
    orders['random'] = np.random.default_rng(seed).permutation(len(readout))
    return orders


def remove(weights, indices):
    """Physically split off whole units, including both sides and hidden biases."""
    a, b, w, d = weights
    cut = np.asarray(indices)
    if (a.ndim != 2 or b.shape != (a.shape[1],) or w.ndim != 2
            or len(b) != len(w) or d.shape != (w.shape[1],)
            or cut.ndim != 1 or cut.dtype.kind not in 'iu' or not 0 < len(cut) < len(w)
            or np.any(cut < 0) or np.any(cut >= len(w)) or len(np.unique(cut)) != len(cut)):
        raise ValueError('invalid split')
    keep = np.delete(np.arange(len(w)), cut)
    body = (a[:, keep].copy(), b[keep].copy(), w[keep].copy(), d.copy())
    part = (cut.copy(), a[:, cut].copy(), b[cut].copy(), w[cut].copy())
    return body, part


def restore(body, part):
    a, b, w, d = body
    cut, u, v, t = part
    n = len(w) + len(t)
    if (cut.shape != (len(t),) or cut.dtype.kind not in 'iu' or not 0 < len(t) < n
            or np.any(cut < 0) or np.any(cut >= n) or len(np.unique(cut)) != len(t)
            or u.shape != (len(a), len(t)) or v.shape != (len(t),)
            or t.shape != (len(t), len(d))):
        raise ValueError('invalid recovery')
    order = np.argsort(np.r_[np.delete(np.arange(n), cut), cut])
    return np.c_[a, u][:, order], np.r_[b, v][order], np.vstack((w, t))[order], d.copy()


def probe(features, labels, folds):
    """Number of correct linear decodes on objects excluded from each fit."""
    if (features.ndim != 2 or not features.shape[1] or labels.shape != (len(features),)
            or labels.dtype.kind not in 'iu' or folds.shape != labels.shape
            or folds.dtype.kind not in 'iu' or not np.isfinite(features).all()
            or np.any(labels < 0) or np.any(labels >= 4) or len(np.unique(folds)) < 2):
        raise ValueError('invalid probe material')
    hits = 0
    target = np.eye(4)[labels]
    for fold in np.unique(folds):
        test = folds == fold
        x, y = features[~test], target[~test]
        center = x.mean(axis=0)
        x = x - center
        coeff = x.T @ np.linalg.solve(x @ x.T + .1*np.eye(len(x)), y - y.mean(0))
        pred = (features[test] - center) @ coeff + y.mean(0)
        hits += int((pred.argmax(1) == labels[test]).sum())
    return hits
