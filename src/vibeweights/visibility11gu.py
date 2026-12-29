"""Estimate receipt rates and validity separately from paid FT questions."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True, slots=True)
class Report:
    seen: tuple
    counts: tuple

    def __post_init__(self):
        if (type(self.seen) is not tuple or type(self.counts) is not tuple
                or len(self.seen) != 8 or len(self.counts) != 8
                or any(type(v) is not bool or type(n) is not int or not 0 <= n <= 5 or (n and not v)
                       for v, n in zip(self.seen, self.counts, strict=True))):
            raise ValueError('inconsistent classroom reports')

    def blind(self):
        return Report((True,)*8, self.counts)


def estimate(history):
    if type(history) is not tuple or any(type(row) is not Report for row in history):
        raise ValueError('invalid report history')
    rates = []
    for side in (slice(4), slice(4,8)):
        seen = sum(sum(row.seen[side]) for row in history)
        good = sum(sum(n > 0 for n in row.counts[side]) for row in history)
        rates.append((Fraction(1+seen, 2+4*len(history)), Fraction(1+good, 2+seen)))
    return tuple(rates)


def loss(forecast, report):
    error = 0
    for i, (seen, count) in enumerate(zip(report.seen, report.counts, strict=True)):
        p, q = forecast[i//4]
        error += (p-int(seen))**2
        if seen:
            error += (q-int(count > 0))**2
    return error


def choose(history):
    """Compare strictly prior forecasts with each new paid report. A tie keeps the full history."""
    if type(history) is not tuple or not history:
        raise ValueError('missing paid reports')
    full, short = estimate(history), estimate(history[-4:])
    regret = sum(loss(estimate(history[max(0,t-4):t]), history[t])
                 - loss(estimate(history[:t]), history[t])
                 for t in range(max(4, len(history)-4), len(history)))
    return regret < 0, (short if regret < 0 else full), full, short


def decide(reports):
    recent, chosen, full, short = choose(reports)
    raw_recent, raw, _, _ = choose(tuple(r.blind() for r in reports))
    estimates = (chosen, raw, full, short)
    accept = tuple(row[0][1] >= row[1][1] for row in estimates)
    return (recent, raw_recent), estimates, accept+(True, False)
