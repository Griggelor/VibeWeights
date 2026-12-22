"""Learn the consequences of a single verified report at fixed horizons."""
import math
from .advice11r import Router as Base, _ALPHA, _DIM, _bits, _loss

HORIZONS = {'h1': (1,), 'h8': (8,), 'h24': (24,), 'combined': (1, 8, 24)}


class Router(Base):
    def __init__(self, n, mode, cost=.04):
        if mode not in HORIZONS:
            raise ValueError('invalid mode')
        super().__init__(n, 'learned', cost)
        self.mode = mode

    def ask(self, forecasts, reported):
        forecasts, reported = self._forecasts(forecasts), _bits(reported)
        return sum(a*b for a, b in zip(self._coef, self._features(forecasts, reported))) > self.cost

    def feedback_window(self, errors, forecasts, report, truth, future):
        """Fit verified versus unverified future hits; leave live routing untouched."""
        try:
            errors = [float(x) for x in errors]
            if len(errors) != self.n or any(not math.isfinite(x) or x < 0 for x in errors):
                raise ValueError('invalid historical errors')
            forecasts = self._forecasts(forecasts)
            report, truth = _bits(report), _bits(truth)
            future = list(future)
            if len(future) != 24:
                raise ValueError('expected 24 future steps')
            future = [(self._forecasts(f), _bits(r), _bits(t)) for f, r, t in future]
        except (TypeError, OverflowError) as exc:
            raise ValueError('invalid window') from exc
        chosen = min(range(self.n), key=errors.__getitem__)
        f = list(self._features(forecasts, report))
        surprise = sum(abs(forecasts[chosen][j]-report[j]) for j in range(2))/2
        f[4], f[7] = surprise, surprise*f[2]
        branches = [[(1-_ALPHA)*e+_ALPHA*_loss(p, target)
                     for e, p in zip(errors, forecasts)] for target in (truth, report)]
        hits, gains = [0, 0], {}
        for step, (votes, public, actual) in enumerate(future, 1):
            for k, branch in enumerate(branches):
                pick = min(range(self.n), key=branch.__getitem__)
                hits[k] += int(tuple(int(p >= .5) for p in votes[pick]) == actual)
                branches[k] = [(1-_ALPHA)*e+_ALPHA*_loss(p, public)
                               for e, p in zip(branch, votes)]
            if step in (1, 8, 24):
                gains[step] = hits[0]-hits[1]
        target = sum(gains[h] for h in HORIZONS[self.mode])/len(HORIZONS[self.mode])
        cf = [sum(a*b for a, b in zip(row, f)) for row in self._cov]
        den = 1+sum(a*b for a, b in zip(f, cf))
        residual = target-sum(a*b for a, b in zip(self._coef, f))
        for i in range(_DIM):
            self._coef[i] += cf[i]*residual/den
            for j in range(_DIM):
                self._cov[i][j] -= cf[i]*cf[j]/den
        self._audits += 1
        return gains

    @classmethod
    def restore(cls, state):
        if not isinstance(state, dict) or state.get('mode') not in HORIZONS:
            raise ValueError('invalid state')
        mode = state['mode']
        base = Base.restore(dict(state, mode='learned'))
        obj = cls(base.n, mode, base.cost)
        obj.__dict__.update(base.__dict__)
        obj.mode = mode
        return obj
