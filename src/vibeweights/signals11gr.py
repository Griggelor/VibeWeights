"""Choose memory from out-of-sample losses on independently observed signals."""
from collections import Counter
from dataclasses import dataclass

from .advice11gf import Card, Model, check
from .assess11fa import encode, pin


ARMS = ('separate', 'frozen', 'cumulative', 'short', 'joint', 'unguarded', 'free')
MODES = ('frozen', 'cumulative', 'short')


def forecast(model, c, a, r):
    # Forecast the truth given only the reply this arm actually purchased.
    counts = model.counts
    yes, no = (1+counts[c.votes, c.risk, b] for b in (True, False))
    if r:
        yes *= (1+counts['reply', c.risk, a, True, r])*(3+counts['paid', c.risk, a, False])
        no *= (1+counts['reply', c.risk, a, False, r])*(3+counts['paid', c.risk, a, True])
    return (1000*yes//(yes+no),
            1000*(6+counts['usage', c.frequent])//(1+counts['cases', c.frequent]),
            visibility(counts))


def visibility(counts):
    return 1000*(7+counts['visible'])//(8+counts['all'])


def combine(initial, summaries, weight):
    model = Model()
    model.counts.update(initial)
    for row in summaries:
        for key, n in row.items():
            model.counts[key] += n*weight
    return model


def modes(strategy, alternatives, history):
    if strategy in MODES:
        return (MODES.index(strategy),)*3
    costs = [sum(row[i] for row in history) for i in range(9)]
    pick = [min(range(3), key=lambda k: costs[3*k+j]) for j in range(3)]
    if strategy == 'joint':
        return (pick[0],)*3
    if strategy != 'unguarded' and visibility(alternatives[pick[2]].counts) < 350:
        pick[0] = min((0, 1), key=lambda k: costs[3*k])
    return tuple(pick)


@dataclass(frozen=True, slots=True)
class Quote:
    """Only factual calls and the predictions made before settlement."""
    key: str
    rows: tuple
    estimates: tuple
    chosen: tuple


def card_data(c):
    return c.votes, c.risk, c.frequent, c.third, c.own, c.delay


class Tracker:
    """Single writer. Each two-period ticket can be resolved exactly once."""
    def __init__(self, owner, prior, strategy='separate'):
        if (type(owner) is not str or not owner or type(prior) is not Model or prior.blind
                or type(strategy) is not str or strategy not in ARMS):
            raise ValueError('invalid tracker')
        self.owner, self.strategy = owner, strategy
        self.initial = prior.counts.copy()
        self.all = Counter()
        self.recent, self.losses = (), ()
        self.pending = ()
        self.turn = 0

    def _models(self):
        return (combine(self.initial, (), 1), combine(self.initial, (self.all,), 4),
                combine(self.initial, self.recent, 32))

    def view(self):
        if len(self.pending) >= 2:
            raise ValueError('settle the due ticket first')
        models = self._models()
        selected = modes(self.strategy, models, self.losses)
        model = models[selected[0]]
        for k in ('usage', 'cases'):
            for hot in (False, True):
                model.counts[k, hot] = models[selected[1]].counts[k, hot]
        return model, selected

    def plan(self, cards, *, limit=None):
        model, _ = self.view()
        return model.plan(cards, 'free' if self.strategy == 'free' else 'learned', limit=limit)

    def issue(self, rows, *, binding=''):
        if (type(rows) is not tuple or type(binding) is not str or any(
                type(r) is not tuple or len(r) != 3 for r in rows)):
            raise ValueError('invalid paid observations')
        model, selected = self.view()
        candidates = self._models()
        predictions, flags, visible = [], [], []
        for c, a, r in rows:
            check(c, a, r, False, 0)
            predictions.append(tuple(forecast(m, c, a, r) for m in candidates))
            flags.append((model.release(c, 0, 0), model.release(c, a, r)))
            visible.append((card_data(c), a, r))
        key = pin(encode(['gr-1', self.owner, self.strategy, self.turn, binding, visible,
                          predictions, selected]))
        ticket = Quote(key, rows, tuple(predictions), selected)
        self.pending += (ticket,)
        self.turn += 1
        return ticket, tuple(flags)

    def settle(self, key, reports):
        """Reports are (visible truth or None, demand). A revoked scope is omitted in full."""
        if (len(self.pending) != 2 or type(key) is not str or key != self.pending[0].key
                or type(reports) is not tuple or len(reports) != len(self.pending[0].rows)):
            raise ValueError('wrong, incomplete or premature settlement')
        due = self.pending[0]
        observed, traffic = [], Counter()
        losses = [0]*9
        selected = [0]*3
        for row, predictions, report in zip(due.rows, due.estimates, reports, strict=True):
            if report is None:  # explicit withdrawal, no learning at all
                continue
            if (type(report) is not tuple or len(report) != 2 or type(report[1]) is not int
                    or report[1] < 0 or report[0] is not None and type(report[0]) is not bool):
                raise ValueError('invalid delayed evidence')
            correct, n = report
            if correct is not None:
                observed.append((*row, correct, n))
            traffic['usage', row[0].frequent] += n
            traffic['cases', row[0].frequent] += 1
            traffic['all'] += 1
            traffic['visible'] += int(correct is not None)
            for k, (p, demand, chance) in enumerate(predictions):
                errors = ((p-1000*correct)**2 if correct is not None else 0,
                          (demand-1000*n)**2, (chance-1000*(correct is not None))**2)
                for j, v in enumerate(errors):
                    losses[3*k+j] += v
                    if k == due.chosen[j]:
                        selected[j] += v
        extra = Model.fit(observed).counts
        # Demand remains observable even when a truth label is absent.
        for key, value in traffic.items():
            extra[key] = value
        self.all.update(extra)
        self.recent = (*self.recent, extra)[-4:]
        self.losses = (*self.losses, tuple(losses))[-4:]
        self.pending = self.pending[1:]
        return (*selected, traffic['visible'], traffic['all'])
