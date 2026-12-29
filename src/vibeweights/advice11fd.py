"""One optional, bounded intervention in a paid EK dialogue."""
from .inquiry11ek import Inquiry

PREFIX = 4
CAP = 100


class MatchedInquiry(Inquiry):
    """Only the experimental tail uses the fixed tariff for word requests."""

    def _options(self, hints):
        for question, utility in super()._options(hints):
            if len(self.log) <= PREFIX or question.kind == 'word':
                yield question, utility


def gate(agent, remaining):
    """Find the smallest integral EK bonus that would actually displace the winner.

    No reservation, labels for unseen examples, vectors or future answers.
    The local control counts unresolved contexts affected by failed questions.
    """
    if len(agent.log) != PREFIX or type(remaining) is not int or remaining < 0:
        raise ValueError('expected paid prefix and available bits')
    failed = {r.question.item for r in agent.log if r.question.kind != 'scene'
              and (r.answer is False or r.answer in ('unknown', 'ambiguous'))}
    gaps = agent.gaps()
    affected = {s for s, path in gaps.items() if path == 'conflict' or agent.bags[s] & failed}
    options = [(q, u) for q, u in agent._options(None) if sum(agent.cost(q)) <= remaining]
    result = dict(failed=len(failed), gaps=len(gaps), affected=len(affected),
                  threshold={}, local={})
    if not options or not affected:
        return result

    def rank(q, utility, bonus):
        return (-utility * (1 + bonus / 100) / sum(agent.cost(q)), q.kind, q.item)

    best, value = min(options, key=lambda pair: rank(*pair, 0))
    target = rank(best, value, 0)
    for q, u in options:
        if (q == best or q.kind == 'scene' or q.kind != best.kind
                or agent.cost(q) != agent.cost(best) or rank(q, u, CAP) >= target):
            continue
        contexts = {s for s in gaps if q.item in agent.bags[s]}
        count = len(contexts & affected)
        if not count:
            continue
        lo, hi = 0, CAP
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if rank(q, u, mid) < target:
                hi = mid
            else:
                lo = mid
        result['threshold'][q.item] = hi
        result['local'][q.item] = round(CAP * count / len(contexts))
    return result
