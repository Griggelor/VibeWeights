"""Unlabelled challenge selection and paired attribution for private sharing."""
import numpy as np


def select_challenges(pool, x, count, rng, candidate=None):
    """Rank unseen inputs by voting consensus, margin and novelty, without labels.

    Return equal-sized deterministic active and random selections. Novelty is
    measured against the candidate centre, not against any held-out exam.
    """
    if count < 2 or count % 2 or count > len(x):
        raise ValueError('challenge count must be even and fit the pool')
    predictions = np.stack([m.predict(x) for m in pool])
    votes = predictions >= .5
    disagreement = (votes != votes[:1]).sum(axis=(0, 2))
    margin = np.abs(predictions.mean(axis=0) - .5).mean(axis=1)
    novelty = np.square(x - x.mean(axis=0)).mean(axis=1)
    changed = np.zeros(len(x)) if candidate is None else np.abs(
        predictions - np.stack([m.predict(x) for m in candidate])).mean(axis=(0, 2))
    if len(x) % 2:
        raise ValueError('candidates must be pairs')
    n = len(x)//2
    change = changed.reshape(n, 2).mean(axis=1)
    disag = disagreement.reshape(n, 2).sum(axis=1)
    marg = margin.reshape(n, 2).mean(axis=1)
    novel = novelty.reshape(n, 2).mean(axis=1)
    order = np.lexsort((np.arange(n), -novel.round(10), marg.round(10), disag, -change.round(10)))
    random = rng.choice(n, count//2, replace=False)
    def expand(indices):
        return (2*indices[:, None] + np.arange(2)).ravel()
    return expand(order[:count//2]), expand(random)


def attribution(original, shared, old_route, new_route, x, y):
    """Pair-level changes: old weights -> shared at old route -> new route."""
    def bits(model):
        rows = ((model.predict(x) >= .5) == y).all(axis=1)
        if len(rows) % 2:
            raise ValueError('expected paired examples')
        return rows.reshape(-1, 2).all(axis=1)
    a, b, c = bits(original[old_route]), bits(shared[old_route]), bits(shared[new_route])
    def changes(left, right):
        return dict(lost=int((left & ~right).sum()), gained=int((~left & right).sum()))
    return dict(original=int(a.sum()), at_original_route=int(b.sum()), routed=int(c.sum()),
                n=len(a), weights=changes(a, b), routing=changes(b, c))
