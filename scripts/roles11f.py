"""Stop paired code questions as soon as both codes support one assignment."""
from dataclasses import replace
from decimal import Decimal

from lesson11e import raw, teacher
from trial_rates07 import rng
from vibeweights.role11e import CODES, HEADS, ROUTES, Record, infer, select, validate
from vibeweights.school10 import require

ARMS = ("active", "random", "active8", "random8")


def assignment(records):
    """Apply the PT11E mean-error threshold to a complete prefix of pairs."""
    groups = {c: [] for c in CODES}
    seen = set()
    for row in records:
        require(row.code in CODES and type(row.confirmed) is bool, "bad evidence")
        require(type(row.x) is tuple and len(row.x) == 4 and row.x[-1] == 1
                and all(type(v) in (float, int) and abs(v) <= 1 for v in row.x),
                "bad role signal")
        validate(row.scores)
        if row.x in seen:
            return ROUTES
        seen.add(row.x)
        groups[row.code].append(row)
    n = len(groups[CODES[0]])
    if not 2 <= n <= 8 or n != len(groups[CODES[1]]):
        return ROUTES
    if n == 8:
        return infer(records)

    votes = []
    for group in groups.values():
        loss = [sum((Decimal(str(r.scores[j])) - int(r.confirmed))**2 for r in group)
                for j in range(2)]
        if abs(loss[0] - loss[1]) <= n * Decimal("0.01"):
            return ROUTES
        votes.append(HEADS[int(loss[1] < loss[0])])
    return (tuple(votes),) if tuple(votes) in ROUTES else ROUTES


def interview(picks, confirm, fixed):
    """Ask the teacher about chosen signals only. The key stays with the host."""
    require(len(picks) == 2 and all(len(group) == 8 for group in picks), "bad schedule")
    records = []
    for pair in zip(*picks, strict=True):
        for code, (x, scores) in zip(CODES, pair, strict=True):
            answer = confirm(code, x)
            require(type(answer) is int and answer in (0, 1), "bad confirmation")
            records.append(Record(code, x, scores, bool(answer)))
        if not fixed and len(records) >= 4 and len(assignment(records)) == 1:
            break
    return assignment(records), records


def check_retraction(records):
    """A missing code or a contradiction must reopen both possibilities."""
    require(assignment([]) == ROUTES, "stale assignment after full withdrawal")
    for code in CODES:
        require(assignment([r for r in records if r.code != code]) == ROUTES,
                "assignment after one-sided withdrawal")
        first = next(r for r in records if r.code == code)
        fault = replace(first, confirmed=not first.confirmed)
        require(assignment(records + [fault]) == ROUTES, "conflicting assignment")


def exam(seed, world, predict, blocked):
    """Each arm reuses its 128 frozen predictions for both code permutations."""
    require(world in ("near", "far", "unrelated"), "unknown classroom")
    answer = teacher(seed, world)
    r = rng("pt11f-anonymous", seed)
    pools = [[raw(r) for _ in range(32)] for _ in CODES]
    signals = {x for group in pools for x in group}
    require(len(signals) == 64 and not blocked.intersection(signals), "role exam overlap")
    routing = {}
    for arm in ARMS:
        picks = []
        for pool in pools:
            scores = [tuple(predict(o, x) for o in HEADS) for x in pool]
            indices = select(scores, arm.removesuffix("8"))
            picks.append([(pool[i], scores[i]) for i in indices])
        counts = dict(correct=0, wrong=0, open=0, labels=0)
        for key in ROUTES:
            def confirm(code, x):
                return answer(key[CODES.index(code)], x)

            allowed, records = interview(picks, confirm, arm.endswith("8"))
            check_retraction(records)
            counts["open" if len(allowed) == 2 else "correct" if key in allowed else "wrong"] += 1
            counts["labels"] += len(records)
        routing[arm] = counts
    blocked.update(signals)
    return dict(routing=routing, forwards=128)
