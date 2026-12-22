"""Online routing and evidence-driven requests for a second source.

Routing uses exponentially discounted prediction errors and no episode identity.
Question value is learned only from verified feedback. Its target is the risk
of a wrong first report causing routing harm: when a report is wrong, the excess
squared loss of the selected snapshot over the best snapshot on the verified
bits, otherwise zero. This is a per-example counterfactual proxy, not a claim
that asking will actually cause that switch or improve later outcomes. The ask
threshold compares the fitted proxy, in mean squared-loss units, with cost.
"""
import math


_ALPHA = .15
_DIM = 8


def _bits(value):
    try:
        value = tuple(value)
    except TypeError as exc:
        raise ValueError('bits must contain two binary values') from exc
    if len(value) != 2 or any(v not in (0, 1) for v in value):
        raise ValueError('bits must contain two binary values')
    return value


def _loss(prediction, bits):
    return sum((p - y) ** 2 for p, y in zip(prediction, bits)) / 2


class Router:
    """Select snapshots from past errors and decide whether to seek verification.

    Call pick before receiving the current forecasts or report. Call ask after
    receiving them. Call observe once after the step, then feedback whenever a
    verified audit arrives; feedback trains only the ask model and does not
    rewrite the time-ordered routing history. Each audit should be supplied once.
    """
    def __init__(self, n, mode, cost=.04):
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError('n must be a positive integer')
        if mode not in ('learned', 'always', 'disagree', 'never'):
            raise ValueError('invalid mode')
        try:
            cost = float(cost)
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError('invalid cost') from exc
        if not math.isfinite(cost) or cost < 0:
            raise ValueError('invalid cost')
        self.n, self.mode, self.cost = n, mode, cost
        self._errors = [.5] * n
        self._coef = [0.0] * _DIM
        self._cov = [[float(i == j) for j in range(_DIM)] for i in range(_DIM)]
        self._updates = 0
        self._audits = 0

    def _forecasts(self, forecasts):
        try:
            forecasts = tuple(tuple(float(p) for p in row) for row in forecasts)
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError('invalid forecasts') from exc
        if (len(forecasts) != self.n or any(len(row) != 2 for row in forecasts)
                or any(not math.isfinite(p) or not 0 <= p <= 1
                       for row in forecasts for p in row)):
            raise ValueError('invalid forecasts')
        return forecasts

    def pick(self):
        """Choose an index solely from past observed prediction errors."""
        return min(range(self.n), key=self._errors.__getitem__)

    def _features(self, forecasts, reported):
        means = [sum(row[j] for row in forecasts) / self.n for j in range(2)]
        # Mean pairwise Bernoulli-vote disagreement and probabilistic spread.
        votes = [sum(row[j] >= .5 for row in forecasts) / self.n for j in range(2)]
        disagreement = sum(4 * v * (1 - v) for v in votes) / 2
        spread = sum(sum((row[j] - means[j]) ** 2 for row in forecasts) / self.n
                     for j in range(2))
        suspicious = sum(abs(means[j] - reported[j]) for j in range(2)) / 2
        chosen = forecasts[self.pick()]
        chosen_surprise = sum(abs(chosen[j] - reported[j]) for j in range(2)) / 2
        uncertainty = sum(4 * p * (1 - p) for p in means) / 2
        return (1.0, disagreement, spread, suspicious, chosen_surprise,
                uncertainty, suspicious * disagreement, chosen_surprise * spread)

    def ask(self, forecasts, reported):
        forecasts, reported = self._forecasts(forecasts), _bits(reported)
        if self.mode == 'always':
            return True
        if self.mode == 'never':
            return False
        if self.mode == 'disagree':
            return any(any((row[j] >= .5) != (forecasts[0][j] >= .5)
                           for row in forecasts[1:]) for j in range(2))
        f = self._features(forecasts, reported)
        return sum(a * b for a, b in zip(self._coef, f)) > self.cost

    def observe(self, forecasts, reported, verified=None):
        forecasts, reported = self._forecasts(forecasts), _bits(reported)
        target = reported if verified is None else _bits(verified)
        self._errors = [(1 - _ALPHA) * error + _ALPHA * _loss(p, target)
                        for error, p in zip(self._errors, forecasts)]
        self._updates += 1

    def feedback(self, forecasts, reported, chosen, truth):
        """Train question value from a delayed, separately verified audit.

        ``chosen`` must be the index actually selected before these forecasts.
        Features do not consult the present routing decision, which may have
        changed since this example was generated.
        """
        forecasts, reported, truth = self._forecasts(forecasts), _bits(reported), _bits(truth)
        if isinstance(chosen, bool) or not isinstance(chosen, int) or not 0 <= chosen < self.n:
            raise ValueError('invalid chosen index')
        f = list(self._features(forecasts, reported))
        # Replace current-pick-dependent features with the historical choice.
        surprise = sum(abs(forecasts[chosen][j] - reported[j]) for j in range(2)) / 2
        f[4], f[7] = surprise, surprise * f[2]
        losses = [_loss(row, truth) for row in forecasts]
        target = (losses[chosen] - min(losses)) if reported != truth else 0.0
        cf = [sum(a*b for a, b in zip(row, f)) for row in self._cov]
        denominator = 1 + sum(a*b for a, b in zip(f, cf))
        residual = target - sum(a*b for a, b in zip(self._coef, f))
        for i in range(_DIM):
            self._coef[i] += cf[i] * residual / denominator
            for j in range(_DIM):
                self._cov[i][j] -= cf[i] * cf[j] / denominator
        self._audits += 1

    def state(self):
        return {'version': 1, 'n': self.n, 'mode': self.mode, 'cost': self.cost,
                'errors': self._errors[:], 'coefficients': self._coef[:],
                'covariance': [row[:] for row in self._cov],
                'updates': self._updates, 'audits': self._audits}

    @classmethod
    def restore(cls, state):
        try:
            if state['version'] != 1:
                raise ValueError('unsupported state version')
            obj = cls(state['n'], state['mode'], state['cost'])
            errors = [float(v) for v in state['errors']]
            coef = [float(v) for v in state['coefficients']]
            cov = [[float(v) for v in row] for row in state['covariance']]
            updates, audits = state['updates'], state['audits']
            if (len(errors) != obj.n or len(coef) != _DIM or len(cov) != _DIM
                    or any(len(row) != _DIM for row in cov)
                    or any(not math.isfinite(v) for v in errors + coef)
                    or any(not math.isfinite(v) for row in cov for v in row)
                    or any(isinstance(v, bool) or not isinstance(v, int) or v < 0
                           for v in (updates, audits))):
                raise ValueError('invalid state')
        except (TypeError, KeyError, OverflowError) as exc:
            raise ValueError('invalid state') from exc
        obj._errors, obj._coef, obj._cov = errors, coef, cov
        obj._updates, obj._audits = updates, audits
        return obj
