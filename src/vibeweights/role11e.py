"""PT11E. Two anonymous codes and two frozen heads. No hidden assignment here."""
from dataclasses import dataclass
from decimal import Decimal
from math import isfinite

from .ambiguity11c import Result, parse
from .school10 import require

CODES = ("Nef", "Lum")
HEADS = ("a", "b")
ROUTES = (HEADS, HEADS[::-1])


@dataclass(frozen=True)
class Record:
    code: str
    x: tuple
    scores: tuple
    confirmed: bool


def validate(scores):
    require(len(scores) == 2 and all(type(p) in (float, int) and isfinite(p)
                                    and 0 <= p <= 1 for p in scores), "invalid predictions")


def select(scores, strategy):
    """No teacher responses are available at selection time."""
    require(strategy in ("active", "random") and len(scores) == 32, "invalid question pool")
    for pair in scores:
        validate(pair)
    indices = range(32)
    if strategy == "active":
        indices = sorted(indices, key=lambda i: -abs(scores[i][0]-scores[i][1]))
    return tuple(indices[:8])


def infer(records):
    """Each code must independently endorse the same bijection by >0.01 MSE."""
    groups = {code:[] for code in CODES}
    seen = set()
    for row in records:
        require(row.code in CODES and type(row.confirmed) is bool, "bad evidence")
        require(type(row.x) is tuple and len(row.x) == 4 and row.x[-1] == 1
                and all(type(v) in (float, int) and abs(v) <= 1 for v in row.x), "bad signal")
        validate(row.scores)
        if row.x in seen:
            # This includes a conflicting report on the very same observation.
            return ROUTES
        seen.add(row.x)
        groups[row.code].append(row)
    votes = []
    for group in groups.values():
        if len(group) != 8:
            return ROUTES
        # Compare summed errors with eight times the declared mean margin.
        # Decimal prevents a rounded-up 0.1 squared from passing the boundary.
        errors = [sum((Decimal(str(r.scores[j]))-int(r.confirmed))**2 for r in group)
                  for j in range(2)]
        if abs(errors[0]-errors[1]) <= Decimal("0.08"):
            return ROUTES
        votes.append(HEADS[int(errors[1] < errors[0])])
    return (tuple(votes),) if tuple(votes) in ROUTES else ROUTES


def read(text):
    """Resolve the codes from the text before consulting any evidence."""
    require(isinstance(text, str), "expected story")
    lines, codes = text.split(". "), []
    for i, line in enumerate(lines):
        if line.startswith("Schalter "):
            code, sep, body = line[9:].partition(" ")
            require(code in CODES and sep and body and not body[0].isspace(), "invalid code")
            codes.append(code)
            lines[i] = "Schalter " + body
    require(len(codes) == 3 and set(codes) == set(CODES), "expected both codes")
    return parse(". ".join(lines)), tuple(codes)


def histories(codes, scores):
    """Each assignment is fixed across all three events, including repeated codes."""
    require(len(scores) == len(codes) == 3 and set(codes) == set(CODES), "bad story inputs")
    for pair in scores:
        validate(pair)
    return {route:tuple(pair[HEADS.index(route[CODES.index(c)])] >= .5
                        for c, pair in zip(codes, scores, strict=True)) for route in ROUTES}


def combine(outcomes, allowed):
    require(allowed in (ROUTES, (ROUTES[0],), (ROUTES[1],)), "unknown assignment")
    first, last = outcomes[allowed[0]], outcomes[allowed[-1]]
    require(first.identity == last.identity, "identity changed between assignments")
    return Result(first.identity, first.quantity if first.quantity == last.quantity else None,
                  first.more if first.more == last.more else None)
