"""Learn question value from independently audited eight-decision branches.

The caller must deliver only independently audited windows after their labels
are available. A branch changes the start report alone; subsequent reports and
forecasts are identical, and no question is asked inside either branch.
"""
from .advice11r import Router as ProxyRouter, _ALPHA, _DIM, _bits, _loss


class Router(ProxyRouter):
    def __init__(self, n, mode='future', cost=.04):
        if mode != 'future':
            raise ValueError('invalid mode')
        super().__init__(n, 'learned', cost)
        self.mode = 'future'

    def ask(self, forecasts, reported):
        forecasts, reported = self._forecasts(forecasts), _bits(reported)
        f = self._features(forecasts, reported)
        return sum(a*b for a, b in zip(self._coef, f)) > self.cost

    def feedback_window(self, errors, start_forecasts, report, truth, future):
        """Fit the total hit difference over eight audited future steps.

        ``errors`` is the routing state before the start decision. Future is
        exactly eight (forecasts, public report, independently audited truth)
        triples in time order. This method never changes live routing errors.
        """
        import math
        try:
            errors = [float(x) for x in errors]
            if len(errors) != self.n or any(not math.isfinite(x) or x < 0 for x in errors):
                raise ValueError('invalid historical errors')
            start_forecasts = self._forecasts(start_forecasts)
            report, truth = _bits(report), _bits(truth)
            future = list(future)
            if len(future) != 8:
                raise ValueError('expected eight future steps')
            future = [(self._forecasts(f), _bits(r), _bits(t)) for f, r, t in future]
        except (TypeError, OverflowError) as exc:
            raise ValueError('invalid window') from exc
        chosen = min(range(self.n), key=errors.__getitem__)
        f = list(self._features(start_forecasts, report))
        surprise = sum(abs(start_forecasts[chosen][j]-report[j]) for j in range(2))/2
        f[4], f[7] = surprise, surprise*f[2]
        branches = [[(1-_ALPHA)*e+_ALPHA*_loss(p, target)
                     for e, p in zip(errors, start_forecasts)] for target in (truth, report)]
        hits = [0, 0]
        for forecasts, public, actual in future:
            for k, branch in enumerate(branches):
                pick = min(range(self.n), key=branch.__getitem__)
                hits[k] += int(tuple(int(p >= .5) for p in forecasts[pick]) == actual)
                branches[k] = [(1-_ALPHA)*e+_ALPHA*_loss(p, public)
                               for e, p in zip(branch, forecasts)]
        target = hits[0]-hits[1]
        cf = [sum(a*b for a, b in zip(row, f)) for row in self._cov]
        den = 1+sum(a*b for a, b in zip(f, cf))
        residual = target-sum(a*b for a, b in zip(self._coef, f))
        for i in range(_DIM):
            self._coef[i] += cf[i]*residual/den
            for j in range(_DIM):
                self._cov[i][j] -= cf[i]*cf[j]/den
        self._audits += 1
        return hits[0]-hits[1]

    @classmethod
    def restore(cls, state):
        if not isinstance(state, dict) or state.get('mode') != 'future':
            raise ValueError('invalid state')
        data = dict(state, mode='learned')
        base = ProxyRouter.restore(data)
        obj = cls(base.n, cost=base.cost)
        obj.__dict__.update(base.__dict__)
        obj.mode = 'future'
        return obj
