"""Candidate invention and feedback-trained value estimation for PT11Q.

This module only consumes observed inputs, hypothesis votes, and feedback supplied
by the caller. It neither evaluates candidates against a world nor obtains labels.
"""
import math
import random


_LIMITS = ((3, 25), (3, 25), (3, 25), (-1, 1), (1, 8), (3, 25), (3, 25))


def _task(x):
    try:
        x = tuple(x)
    except TypeError as exc:
        raise ValueError('task must be a seven-element sequence') from exc
    if (len(x) != 7 or any(isinstance(v, bool) or not isinstance(v, int)
                            for v in x)
            or any(not lo <= v <= hi for v, (lo, hi) in zip(x, _LIMITS))
            or x[3] not in (-1, 1)):
        raise ValueError('invalid task')
    return x


def invent(seed, examples, count=16, eligible=None):
    """Return (novel candidates, attempts), using a local deterministic RNG.

    Examples are observed seven-element task sequences. Every generated proposal,
    including duplicates and ineligible ones, counts as an attempt. A bounded
    budget permits partial results when eligibility is restrictive. The callback
    must be deterministic if reproducibility is required.
    """
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError('count must be a nonnegative integer')
    if eligible is None:
        eligible = lambda x: True
    if not callable(eligible):
        raise ValueError('eligible must be callable')
    observed = list(dict.fromkeys(_task(x) for x in examples))
    seen = set(observed)
    rng = random.Random(seed)
    result = []
    attempts = 0
    # Bound failed proposals even for an empty or tiny eligible partition.
    budget = count * 100
    while len(result) < count and attempts < budget:
        attempts += 1
        mode = rng.randrange(3) if observed else 2
        if mode == 0:
            x = list(rng.choice(observed))
            for i in rng.sample(range(7), rng.randint(1, 3)):
                lo, hi = _LIMITS[i]
                x[i] = -x[i] if i == 3 else rng.randint(lo, hi)
        elif mode == 1:
            a, b = rng.choice(observed), rng.choice(observed)
            x = [rng.choice((a[i], b[i])) for i in range(7)]
            # A local mutation lets even a single example generate new tasks.
            i = rng.randrange(7)
            lo, hi = _LIMITS[i]
            x[i] = -x[i] if i == 3 else rng.randint(lo, hi)
        else:
            x = [rng.choice((-1, 1)) if i == 3 else rng.randint(lo, hi)
                 for i, (lo, hi) in enumerate(_LIMITS)]
        x = tuple(x)
        if x not in seen and eligible(x):
            result.append(x)
            seen.add(x)
    return result, attempts


class Value:
    """Online regularized least-squares estimator with a disagreement prior.

    One observation is a host-measured gain, not a task label. The covariance
    update is O(d²), with a fixed, small feature vector and no stored examples.
    Estimates are clipped to the feedback range; updates use the unclipped model.
    """
    _DIM = 1 + 1 + 7 + 7 + 21

    def __init__(self):
        self._coef = [0.0] * self._DIM
        self._coef[1] = 0.25
        self._cov = [[float(i == j) for j in range(self._DIM)]
                     for i in range(self._DIM)]
        self._observations = 0

    def features(self, x, votes, weights):
        x = _task(x)
        votes, weights = tuple(votes), tuple(weights)
        if not votes or len(votes) != len(weights):
            raise ValueError('votes and weights must have equal nonzero length')
        if any(v not in (0, 1) for v in votes):
            raise ValueError('votes must be binary')
        try:
            weights = tuple(float(w) for w in weights)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError('weights must be finite and nonnegative') from exc
        if any(not math.isfinite(w) or w < 0 for w in weights):
            raise ValueError('weights must be finite and nonnegative')
        # Scale first to avoid overflow for very large but finite weights.
        scale = max(weights)
        if not scale:
            raise ValueError('weights must have positive total')
        weights = [w / scale for w in weights]
        total = sum(weights)
        p = sum(w for v, w in zip(votes, weights) if v == 1) / total
        disagreement = 4 * p * (1 - p)
        raw = [float(v) if i == 3 else 2 * (v - lo) / (hi - lo) - 1
               for i, (v, (lo, hi)) in enumerate(zip(x, _LIMITS))]
        return tuple([1.0, disagreement] + raw + [disagreement * v for v in raw]
                     + [raw[i] * raw[j] for i in range(7) for j in range(i + 1, 7)])

    @classmethod
    def _vector(cls, features):
        try:
            f = tuple(float(v) for v in features)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError('invalid feature vector') from exc
        if len(f) != cls._DIM or any(not math.isfinite(v) or abs(v) > 1 for v in f):
            raise ValueError('invalid feature vector')
        return f

    def estimate(self, features):
        f = self._vector(features)
        value = sum(a * b for a, b in zip(self._coef, f))
        return max(-1.0, min(1.0, value))

    def observe(self, features, gain):
        f = self._vector(features)
        try:
            gain = float(gain)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError('gain must be finite and in [-1, 1]') from exc
        if not math.isfinite(gain) or not -1 <= gain <= 1:
            raise ValueError('gain must be finite and in [-1, 1]')
        cf = [sum(a * b for a, b in zip(row, f)) for row in self._cov]
        denominator = 1.0 + sum(a * b for a, b in zip(f, cf))
        residual = gain - sum(a * b for a, b in zip(self._coef, f))
        for i in range(self._DIM):
            self._coef[i] += cf[i] * residual / denominator
            for j in range(self._DIM):
                self._cov[i][j] -= cf[i] * cf[j] / denominator
        self._observations += 1

    def state(self):
        return {'version': 1, 'coefficients': self._coef[:],
                'covariance': [row[:] for row in self._cov],
                'observations': self._observations}

    @classmethod
    def restore(cls, state):
        try:
            if state['version'] != 1:
                raise ValueError('unsupported state version')
            coef = [float(v) for v in state['coefficients']]
            cov = [[float(v) for v in row] for row in state['covariance']]
            n = state['observations']
            if (len(coef) != cls._DIM or len(cov) != cls._DIM
                    or any(len(row) != cls._DIM for row in cov)
                    or any(not math.isfinite(v) for v in coef)
                    or any(not math.isfinite(v) for row in cov for v in row)
                    or isinstance(n, bool) or not isinstance(n, int) or n < 0):
                raise ValueError('invalid state')
        except (KeyError, TypeError, OverflowError) as exc:
            raise ValueError('invalid state') from exc
        obj = cls()
        obj._coef, obj._cov, obj._observations = coef, cov, n
        return obj
