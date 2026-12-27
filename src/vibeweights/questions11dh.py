"""Rank questions using only evidence available before consulting the sources."""
from dataclasses import dataclass
from math import fsum

from .open11df import infer


@dataclass(frozen=True)
class Priority:
    pair: tuple
    margin: float
    local: float
    downstream: float
    uses: int


def loss(decision, mass):
    """False asserted polarities cost four. Missing a required polarity costs one."""
    return fsum(p * (4*int(decision in (0, 1)) + int(label in (0, 1)))
                for label, p in enumerate(mass) if decision != label)


def priorities(cases, counts, score):
    """One-step expected reduction. Interacting questions are not jointly optimized."""
    records = {}
    for c in cases:
        before = infer(c, counts, score)
        cost = loss(before.decision, before.mass)
        for word, p, q, _ in before.links:
            for rule, prob in zip(c.rules, (p, q), strict=True):
                if not 0 < prob < 1:
                    continue
                pair = rule[1], word
                conditional = []
                for value, weight in ((True, prob), (False, 1-prob)):
                    after = infer(c, counts, score, evidence={pair: value})
                    conditional.append(weight*loss(after.decision, after.mass))
                local = 4*(1-prob) if prob >= .5 else prob
                records.setdefault(pair, []).append((abs(prob-.5), local, cost-fsum(conditional)))
    return {pair: Priority(pair, fsum(r[0] for r in rows)/len(rows),
                           fsum(r[1] for r in rows), fsum(r[2] for r in rows), len(rows))
            for pair, rows in records.items()}


def choose(records, method, budget):
    if (method not in ('margin', 'local', 'downstream') or type(budget) is not int
            or not 0 <= budget <= len(records)):
        raise ValueError('invalid question method or budget')
    sign = 1 if method == 'margin' else -1
    return tuple(sorted(records, key=lambda pair: (
        round(sign*getattr(records[pair], method), 10), pair))[:budget])


def consult(case, counts, score, book, scope):
    """Book owns vote consensus. Do not combine two mutually exclusive confirmations."""
    if book.scope != scope:
        raise ValueError('feedback belongs to a different world')
    known = {}
    for word in sorted({f[1] for f in case.facts} - {r[1] for r in case.rules}):
        alternatives = [(r[1], word) for r in case.rules]
        values = [book.resolve(pair) for pair in alternatives]
        if values == [True, True]:
            return None
        known.update((pair, vote) for pair, vote in zip(alternatives, values, strict=True)
                     if vote is not None)
    return infer(case, counts, score, evidence=known).decision
