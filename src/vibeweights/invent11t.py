"""Deterministic, label-free pair invention and committee selection.

Only confirmed past labels supplied to ``committee`` are used. Candidate
selection never consults labels or a task oracle.
"""
import random

from .curiosity11q import _LIMITS, _task


def _mutate(rng, task):
    out = list(task)
    for i in rng.sample(range(7), rng.randint(2, 4)):
        lo, hi = _LIMITS[i]
        if i == 3:
            out[i] = -out[i]
        else:
            v = rng.randrange(lo, hi)
            out[i] = v + (v >= out[i])
    return tuple(out)


def propose(seed, history, eligible, count=64):
    """Return novel eligible pairs and the number of attempted pairs.

    Each second case differs in 2–4 fields from its first case. Every case is
    distinct from history and from all other returned cases. Raise RuntimeError
    if the bounded search cannot fill the requested batch.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError('count must be a nonnegative integer')
    if not callable(eligible):
        raise ValueError('eligible must be callable')
    observed, errors = [], []
    for x, error in history:
        x = _task(x)
        if not isinstance(error, bool):
            raise ValueError('error flag must be a bool')
        observed.append(x)
        if error:
            errors.append(x)
    rng = random.Random(seed)
    seen = set(observed)
    result = []
    attempts = 0
    while len(result) < count and attempts < count * 500:
        attempts += 1
        if observed:
            pool = errors if errors and rng.randrange(2) == 0 else observed
            x = _mutate(rng, rng.choice(pool))
        else:
            x = tuple(rng.choice((-1, 1)) if i == 3 else rng.randint(lo, hi)
                      for i, (lo, hi) in enumerate(_LIMITS))
        x2 = _mutate(rng, x)
        if x in seen or x2 in seen or not eligible(x) or not eligible(x2):
            continue
        result.append((x, x2))
        seen.update((x, x2))
    if len(result) != count:
        raise RuntimeError('sampling limit reached')
    return result, attempts


def _probabilities(value, name):
    import numpy as np
    try:
        arr = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'invalid {name}') from exc
    if not np.isfinite(arr).all() or (arr < 0).any() or (arr > 1).any():
        raise ValueError(f'{name} must be finite probabilities')
    return arr


def committee(past, y, k=5):
    """Choose accurate, behaviorally diverse expert indices from past data.

    First choose lowest mean Brier loss; subsequent choices maximize the mean
    of (1 - Brier loss) and binary disagreement with the selected experts.
    Threshold is 0.5 and ties resolve by expert index.
    """
    import numpy as np
    past = _probabilities(past, 'past')
    y = _probabilities(y, 'y')
    if (past.ndim != 3 or past.shape[0] == 0 or past.shape[1] == 0
            or past.shape[2] != 2 or y.shape != (past.shape[0], 2)
            or not np.isin(y, [0, 1]).all()):
        raise ValueError('expected past (n, experts, 2) and binary y (n, 2)')
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= past.shape[1]:
        raise ValueError('k must be between zero and number of experts')
    accuracy = 1 - ((past - y[:, None, :]) ** 2).mean(axis=(0, 2))
    votes = past >= .5
    selected = []
    disagreement = np.zeros(len(accuracy))
    for j in range(k):
        score = accuracy + disagreement/max(1, j)
        score[selected] = -np.inf
        best = int(score.argmax())
        selected.append(best)
        disagreement += (votes != votes[:, best:best+1]).mean(axis=(0, 2))
    return selected


def select(probs, indices, count=16, explore=True):
    """Return pair indices balanced across vote-split signatures.

    Reserve ceil(count/4) positions, when available, for unanimous pairs with
    lowest average confidence. Other positions favor underrepresented split
    signatures, then stronger disagreement. Ties use the original pair index.
    """
    import numpy as np
    probs = _probabilities(probs, 'probs')
    if probs.ndim != 4 or probs.shape[1] == 0 or probs.shape[2:] != (2, 2):
        raise ValueError('expected probs (pairs, experts, 2, 2)')
    if isinstance(count, bool) or not isinstance(count, int) or not 0 <= count <= len(probs):
        raise ValueError('invalid count')
    if not isinstance(explore, bool):
        raise ValueError('explore must be a bool')
    indices = list(indices)
    if (not indices or any(isinstance(i, bool) or not isinstance(i, int)
                           or i < 0 or i >= probs.shape[1] for i in indices)
            or len(set(indices)) != len(indices)):
        raise ValueError('invalid committee indices')
    subset = probs[:, indices, :, :]
    votes = subset >= .5
    ones = votes.sum(axis=1)
    m = len(indices)
    split = np.minimum(ones, m - ones)
    consensus = ((probs >= .5) == (probs[:, :1] >= .5)).all(axis=(1, 2, 3))
    signatures = [tuple(sorted(map(int, row.flat), reverse=True)) for row in split]
    chosen = []
    if explore:
        unanimous = [i for i in range(len(probs)) if consensus[i]]
        unanimous.sort(key=lambda i: (float(np.abs(probs[i] - .5).mean()), i))
        chosen.extend(unanimous[:min((count + 3) // 4, len(unanimous))])
    remaining = set(range(len(probs))) - set(chosen)
    totals = split.sum(axis=(1, 2)).tolist()
    counts = {}
    for i in chosen:
        counts[signatures[i]] = counts.get(signatures[i], 0) + 1
    while len(chosen) < count:
        i = min(remaining, key=lambda j: (counts.get(signatures[j], 0),
                                         -totals[j], j))
        chosen.append(i)
        remaining.remove(i)
        counts[signatures[i]] = counts.get(signatures[i], 0) + 1
    return chosen
