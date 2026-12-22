"""Private competing explanations and question selection from observed evidence."""
import numpy as np
from .factors11aa import choose, logits
from .school10 import require


def evidence_loss(model, c, v, likelihood):
    z = logits(model['kind'], [np.asarray(a) for a in model['arrays']])
    p = 1 / (1 + np.exp(-np.clip(z[c, v], -25, 25)))
    return float(-np.log((1-p)*likelihood[:, 0] + p*likelihood[:, 1]).mean())


def shortlist(models, c, v, likelihood, tolerance=.02):
    """Keep every independently constructed explanation near the best data fit."""
    require(len(models) >= 2 and tolerance >= 0, 'invalid candidates')
    losses = [evidence_loss(m, c, v, likelihood) for m in models]
    best = min(losses)
    selected = [m for m, loss in zip(models, losses) if loss <= best + tolerance]
    require(len(selected) >= 2, 'insufficient competing explanations')
    return selected, losses


def dream(models, pool, order):
    """Pick maximal binary disagreement; pre-shuffled order resolves ties."""
    require(len(models) >= 2 and len(pool) > 0 and sorted(order) == list(range(len(pool))),
            'invalid question pool')
    votes = [sum(choose(m, *pair) for m in models) for pair in pool]
    disagreement = [n*(len(models)-n) for n in votes]
    index = max(order, key=lambda i: disagreement[i])
    return pool[index], disagreement


def soft_dream(models, pool, order):
    """Maximize variance of probabilities, treating numerical ties equally."""
    require(len(models) >= 2 and len(pool) > 0 and sorted(order) == list(range(len(pool))),
            'invalid question pool')
    probs = []
    for model in models:
        z = logits(model['kind'], [np.asarray(a) for a in model['arrays']])
        probs.append([1 / (1 + np.exp(-np.clip(z[c, v], -25, 25))) for c, v in pool])
    variance = np.var(probs, axis=0).tolist()
    best = max(variance)
    ties = [k for k in order if best-variance[k] <= 1e-12]
    return pool[ties[0]], variance, len(ties)
