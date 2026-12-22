"""Unlabelled pair invention and feedback-driven selection.

The caller supplies all observations, predictions and measured gains; no task
labels or world functions are consulted here.
"""
import random

from .curiosity11q import _LIMITS, _task, Value


def _change(rng, x):
    x = list(x)
    i = rng.randrange(7)
    if i == 3:
        x[i] = -x[i]
    else:
        lo, hi = _LIMITS[i]
        v = rng.randrange(lo, hi)
        x[i] = v + (v >= x[i])
    return tuple(x)


def propose(seed, history, eligible, count=64):
    """Produce novel eligible pairs differing in exactly one field.

    Attempts count every generated pair, including rejected pairs. A bounded
    search raises RuntimeError if it cannot produce the requested count.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError('count must be a nonnegative integer')
    if not callable(eligible):
        raise ValueError('eligible must be callable')
    observed, mistakes = [], []
    for x, mistake in history:
        x = _task(x)
        if not isinstance(mistake, bool):
            raise ValueError('mistake must be a bool')
        observed.append(x)
        if mistake:
            mistakes.append(x)
    seen = set(observed)
    rng = random.Random(seed)
    result = []
    attempts = 0
    budget = count * 500
    while len(result) < count and attempts < budget:
        attempts += 1
        choice = rng.randrange(4)
        if choice == 0 and mistakes:
            x = _change(rng, rng.choice(mistakes))
        elif choice == 1 and observed:
            x = _change(rng, rng.choice(observed))
        else:
            x = tuple(rng.choice((-1, 1)) if i == 3 else rng.randint(lo, hi)
                      for i, (lo, hi) in enumerate(_LIMITS))
        x2 = _change(rng, x)
        if x in seen or x2 in seen or not eligible(x) or not eligible(x2):
            continue
        result.append((x, x2))
        seen.update((x, x2))
    if len(result) != count:
        raise RuntimeError('sampling limit reached')
    return result, attempts


def _normalized(x):
    return tuple(float(v) if i == 3 else 2 * (v - lo) / (hi - lo) - 1
                 for i, (v, (lo, hi)) in enumerate(zip(x, _LIMITS)))


class Selector:
    """Rank proposals by disagreement, mistakes, learned gain, or random order.

    Features are the batch's individual pair vectors. Feedback learns from the
    mean vector because the supplied gain measures the whole selected batch.
    Ranking itself does not change model state.
    """
    MODES = ('disagree', 'history', 'gain', 'random')

    def __init__(self, mode):
        if mode not in self.MODES:
            raise ValueError('unknown selector mode')
        self.mode = mode
        self._value = Value()

    def rank(self, seed, pairs, votes, history, n=16):
        import numpy as np
        pairs = [(_task(a), _task(b)) for a, b in pairs]
        if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= len(pairs):
            raise ValueError('n must be between zero and the number of pairs')
        try:
            votes = np.asarray(votes, dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError('invalid votes') from exc
        if (votes.ndim != 4 or votes.shape[0] != len(pairs)
                or votes.shape[1] == 0 or votes.shape[2:] != (2, 2)
                or not np.isfinite(votes).all() or (votes < 0).any()
                or (votes > 1).any()):
            raise ValueError('votes must have shape (pairs, experts, 2, 2) and be probabilities')
        errors = [_normalized(_task(x)) for x, mistake in history if mistake]
        # Variance of predictions across experts, averaged across both cases and outputs.
        disagreements = np.var(votes, axis=1).mean(axis=(1, 2)) * 4
        features = []
        for (a, b), d in zip(pairs, disagreements):
            raw = [(u + v) / 2 for u, v in zip(_normalized(a), _normalized(b))]
            # Keep Value's established 37-dimensional, bounded feature layout.
            features.append(tuple([1.0, float(d)] + raw + [float(d) * v for v in raw]
                                  + [raw[i] * raw[j] for i in range(7) for j in range(i + 1, 7)]))
        rng = random.Random(seed)
        tie = list(range(len(pairs)))
        rng.shuffle(tie)
        if self.mode == 'random':
            order = tie
        else:
            if self.mode == 'disagree':
                scores = disagreements
            elif self.mode == 'gain':
                scores = [self._value.estimate(f) for f in features]
            else:
                if errors and pairs:
                    cases = np.asarray([[_normalized(x) for x in pair] for pair in pairs])
                    distances = np.abs(cases[:, :, None, :] - np.asarray(errors)[None, None, :, :])
                    scores = 1 - distances.sum(axis=3).min(axis=(1, 2)) / 14
                else:
                    scores = np.zeros(len(pairs))
            order = sorted(tie, key=lambda i: scores[i], reverse=True)
        indices = order[:n]
        return indices, [features[i] for i in indices]

    def feedback(self, features, gain):
        vectors = [self._value._vector(f) for f in features]
        if not vectors:
            raise ValueError('feedback requires at least one feature vector')
        mean = tuple(sum(v[i] for v in vectors) / len(vectors)
                     for i in range(self._value._DIM))
        self._value.observe(mean, gain)

    def state(self):
        return {'version': 1, 'mode': self.mode, 'value': self._value.state()}

    @classmethod
    def restore(cls, state):
        try:
            if state['version'] != 1:
                raise ValueError('unsupported state version')
            obj = cls(state['mode'])
            obj._value = Value.restore(state['value'])
            return obj
        except (KeyError, TypeError) as exc:
            raise ValueError('invalid state') from exc
