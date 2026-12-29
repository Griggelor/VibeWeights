"""Mehrstufige Hinweise auf bereits zugelassene FD-Wörter."""
from itertools import combinations
from math import fsum, prod
from random import Random

from .advice11fd import CAP

FIXED = ('none', 'once', 'local', 'reverse', 'constant')
TRIALS = FIXED[2:] + tuple(f'split{i:02}' for i in range(16))
LOCAL = FIXED[:2] + TRIALS


def alternatives(local):
    """Alle Eingriffe ändern nur Prioritäten. Keine Unterrichtsantworten."""
    if any(type(n) is not int or not 0 <= n <= CAP for n in local.values()):
        raise ValueError('invalid local scores')
    arms = dict(none={}, once=local, local=local,
                reverse={w: CAP-n for w, n in local.items()},
                constant=dict.fromkeys(local, CAP))
    for start, key in enumerate(TRIALS[3:]):
        order = sorted(local)
        Random(start).shuffle(order)
        arms[key] = dict.fromkeys(order[:(len(order)+1)//2], CAP)
    return arms


def probabilities(actor):
    """Invert the EK coverage correction once, before simulated feedback."""
    gaps = actor.gaps()
    contexts = {s: actor.bags[s] for s in sorted(gaps)}
    chances = {}
    for q, utility in actor._options(None):
        if q.kind == 'word':
            n = sum(q.item in bag for bag in contexts.values())
            weight = n * (1 - n/len(contexts))
            chances[q.item] = utility / weight if weight else 0.
    return contexts, chances


def predicted(contexts, chances, requests):
    if len(set(requests)) != len(requests):
        raise ValueError('repeated word')
    return round(fsum(1 - prod(1 - chances[w] for w in requests if w in bag)
                      for bag in contexts.values()), 9)


def comparison(rows):
    higher = lower = tied = 0
    for a, b in combinations(TRIALS, 2):
        x, y = rows[a], rows[b]
        direction = (x['estimate'] - y['estimate']) * (y['cost'] - x['cost'])
        higher += direction > 0
        lower += direction < 0
        tied += direction == 0
    best = max(TRIALS, key=lambda a: rows[a]['estimate'])
    return dict(concordant=higher, discordant=lower, tied=tied, choice=best,
                chosen_cost=rows[best]['cost'],
                safe_gains=sum(rows[k]['safe_gain'] for k in TRIALS),
                changed=sum(rows[k]['effective'] for k in TRIALS))


def eligible(comparisons):
    checks = tuple(comparisons)
    return (sum(c['safe_gains'] > 0 for c in checks) >= 2
            and sum(c['concordant'] > c['discordant'] for c in checks) >= 2
            and sum(c['concordant'] - c['discordant'] for c in checks) > 0)
