"""PT10A: selective transfer with a finite, deliberately incomplete rule set.

Question selection receives candidates but neither the held-out case nor its label.
"""
from itertools import product

from .hypotheses09 import rule_space

CASES = tuple(product((0, 1), repeat=3))
INTERIOR = CASES[1:-1]
INITIAL = ((CASES[0], 0), (CASES[-1], 1))


def _table(fn):
    return tuple(int(fn(case)) for case in CASES)


def original_models():
    return tuple((rule.name, _table(rule.apply)) for rule in rule_space())


def expanded_models():
    models = list(original_models())
    for i, j in ((0, 2), (1, 2)):
        models.extend(((f"and{i}{j}", _table(lambda x, i=i, j=j: x[i] and x[j])),
                       (f"or{i}{j}", _table(lambda x, i=i, j=j: x[i] or x[j]))))
    models.extend((("majority", _table(lambda x: sum(x) >= 2)),
                   ("parity", _table(lambda x: sum(x) % 2))))
    return tuple(models)


def mechanisms():
    """All tables satisfying the endpoint observations, in lexical order."""
    return tuple((0, *bits, 1) for bits in product((0, 1), repeat=6))


def _case(case):
    case = tuple(case)
    if case not in CASES:
        raise ValueError("case must contain three binary features")
    return case


def choose(models, candidates, challenge=False):
    """Maximize minority vote; ties, including challenges, use lexical order."""
    candidates = tuple(_case(case) for case in candidates)
    if len(set(candidates)) != len(candidates):
        raise ValueError("duplicate candidates")
    if not models:
        return None
    votes = [(case, sum(table[CASES.index(case)] for _, table in models))
             for case in sorted(candidates)]
    if challenge:
        unanimous = [case for case, ones in votes if ones in (0, len(models))]
        if unanimous:
            return unanimous[0]
    splits = [(min(ones, len(models) - ones), case) for case, ones in votes]
    if not splits or max(score for score, _ in splits) == 0:
        return None
    best = max(score for score, _ in splits)
    return next(case for score, case in splits if score == best)


def run_session(models, observations, candidates, budget, observe, target, challenge=False):
    """Query without target access, then predict only if surviving models agree.

    Missing evidence and observations outside the surviving model set fail closed.
    The challenge is eligible only on the third request, after two splits.
    """
    if type(budget) is not int or budget < 0 or (challenge and budget != 3):
        raise ValueError("invalid budget")
    target = _case(target)
    remaining = [_case(case) for case in candidates]
    if len(set(remaining)) != len(remaining) or target in remaining:
        raise ValueError("candidates must be distinct and exclude the target")
    survivors = tuple(models)
    requests = []
    status = "ok"
    for case, value in observations:
        case = _case(case)
        if value is None:
            status = "missing"
            break
        if value not in (0, 1):
            status = "conflict"
            break
        if case == target:
            raise ValueError("held-out label present in observations")
        survivors = tuple(m for m in survivors if m[1][CASES.index(case)] == value)
        if not survivors:
            status = "conflict"
            break
    while status == "ok" and len(requests) < budget:
        question = choose(survivors, remaining, challenge and len(requests) == 2)
        if question is None:
            break
        remaining.remove(question)
        response = observe(question)
        requests.append((question, response))
        if response is None:
            status = "missing"
            break
        if response not in (0, 1):
            status = "conflict"
            break
        survivors = tuple(m for m in survivors if m[1][CASES.index(question)] == response)
        if not survivors:
            status = "conflict"
            break
    answer = None
    if status == "ok":
        votes = {table[CASES.index(target)] for _, table in survivors}
        if len(votes) == 1:
            answer = votes.pop()
        else:
            status = "unidentifiable" if votes else "conflict"
    return {"answer": answer, "status": status, "requests": tuple(requests),
            "survivors": tuple(name for name, _ in survivors)}


def open_world_decision(observations, target):
    """Require agreement over all possible endpoint-compatible tables.

    An external host can use this veto when no restriction on the mechanism
    is justified. Never treat a closed-model conjecture as an observation.
    """
    target = _case(target)
    possible = mechanisms()
    for case, value in observations:
        case = _case(case)
        if value is None:
            return None, "missing"
        if type(value) is not int or value not in (0, 1):
            return None, "conflict"
        possible = tuple(t for t in possible if t[CASES.index(case)] == value)
        if not possible:
            return None, "conflict"
    answers = {t[CASES.index(target)] for t in possible}
    if len(answers) == 1:
        return answers.pop(), "supported"
    return None, "unidentified_mechanism"
