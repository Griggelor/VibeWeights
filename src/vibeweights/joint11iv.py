"""Credit for complete orders on the bought path, before any new purchase."""
from dataclasses import dataclass
from itertools import combinations

from .budget11hz import Allowance, LEARN, credit, price


@dataclass(frozen=True, slots=True)
class Outcome:
    single: tuple
    joint: tuple
    local_peers: tuple
    solved: tuple  # purchased and local out of eight overlapping orders


def measure(words, own, lessons, head):
    """Two rounds of four answers. Drop one purchased activity at a time."""
    if type(words) is not tuple or len(words) != 4:
        raise ValueError('expected four activities')
    singles = credit(words, own, lessons, head)
    if tuple(w for w, _, _ in lessons) != tuple(w for w in words for _ in range(2)):
        raise ValueError('ambiguous order of feedback rounds')
    transfer, alone = [0]*4, [0]*4
    solved = [0, 0]
    for batch in (lessons[::2], lessons[1::2]):
        def hits(model):
            return [(model.score(w, x) < 0) == (y < 0) for w, x, y in batch]
        bought, local = hits(head), hits(own)
        for group in combinations(range(4), 3):
            solved[0] += all(bought[k] for k in group)
            solved[1] += all(local[k] for k in group)
            for i in group:
                delta = bought[i] - local[i]
                if all(bought[k] for k in group if k != i):
                    transfer[i] += delta
                if all(local[k] for k in group if k != i):
                    alone[i] += delta
    return Outcome(singles, tuple(transfer), tuple(alone), tuple(solved))


def check(plan, gains, bound):
    if (type(plan) is not tuple or type(gains) is not tuple or len(plan) != 4 or len(gains) != 4
            or any(a not in LEARN or type(g) is not int or abs(g) > bound or (a == '-' and g)
                   for a, g in zip(plan, gains, strict=True))):
        raise ValueError('impossible purchase or outcome')


def accumulate(table, counts, plan, gains, *, pooled=False, single=False):
    check(plan, gains, 2 if single else 6)
    if len(counts) != 4 or any(type(n) is not int or n < 0 for n in counts):
        raise ValueError('invalid experience')
    for count, action, gain in zip(counts, plan, gains, strict=True):
        if action != '-':
            key = (not pooled and count > 8, action)
            total, n = table.get(key, (0, 0))
            table[key] = (total+gain, n+1)


def choose(demand, counts, limit, table, *, pooled=False, previous=None, retain_mix=False):
    """Score in units of two probes as for IC. A probe occurs in three triples."""
    Allowance(limit)
    if (len(demand) != 4 or len(counts) != 4
            or any(type(n) is not int or n < 0 for n in (*demand, *counts))):
        raise ValueError('invalid context')
    if previous is not None:
        plan, gains = previous
        check(plan, gains, 6)
    if retain_mix:
        if previous is None:
            raise ValueError('missing earlier purchase')
        mix = tuple(sorted('XY' if x == 'YX' else x for x in plan))
        if sum(map(price, mix)) > limit:
            raise ValueError('unfunded earlier mix')
    frontier = {(0, ()): (0, ())}
    for i, (need, count) in enumerate(zip(demand, counts, strict=True)):
        expanded = {}
        for action in LEARN:
            total, n = table.get((not pooled and count > 8, action), (0, 0))
            if (type(total) is not int or type(n) is not int or n < 0 or abs(total) > 6*n
                    or (action == '-' and (n or total))):
                raise ValueError('impossible joint credit')
            score = 1000*total//(3*(n+4))
            if previous is not None and action == plan[i]:
                score += 250*gains[i]//3
            for (spent, used), (value, prefix) in frontier.items():
                cost = spent+price(action)
                if cost <= limit:
                    candidate = (value+score*need, prefix+(action,))
                    key = (cost, used)
                    if retain_mix:
                        kind = 'XY' if action == 'YX' else action
                        if used.count(kind) >= mix.count(kind):
                            continue
                        key = (cost, tuple(sorted((*used, kind))))
                    if key not in expanded or expanded[key] < candidate:
                        expanded[key] = candidate
        frontier = expanded
    return max((value, -cost, seq) for (cost, _), (value, seq) in frontier.items())[2]
