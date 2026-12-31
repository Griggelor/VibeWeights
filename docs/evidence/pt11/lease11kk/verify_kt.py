"""Recompute every KT choice and its accounting from previously verified KS rows."""
from hashlib import sha256
from itertools import product
import json
from math import exp, fsum
from pathlib import Path
from random import Random
import sys


SEEDS = range(28300, 28316)
MODES = ('all', 'half', 'none', 'fall', 'rise')
VARIANTS = ('learned', 'random', 'carry', 'full', 'majority')
KR = '6ef9d460c61a514f7cd8a9d854d0bd83af233660ebe9459355047820726c423c'


def wire(record):
    return json.dumps(record, sort_keys=True, separators=(',', ':')).encode('ascii') + b'\n'


def inputs(raw):
    source = json.loads(raw)
    if (raw != wire(source) or source['schema'] != 'vw-holdout-1'
            or type(source['published']) is not int or source['published'] != 0
            or source['kr'] != KR):
        raise ValueError('KT needs the verified KS archive')
    table = {}
    keys = product(SEEDS, range(12), MODES[:3])
    for key, row in zip(keys, source['rows'], strict=True):
        own, picks, effects = row['own'], row['picks'], row['effects']
        if (key != (row['seed'], row['t'], row['mode'])
                or type(own) is not int or not 0 <= own <= 16
                or len(picks) != 6 or any(type(i) is not int or i not in range(8) for i in picks)
                or len(effects) != 8 or effects[0] != [0, 0]
                or any(type(r) is not int or type(h) is not int or not 0 <= r <= 16-own
                       or not 0 <= h <= own for r, h in effects)):
            raise ValueError('KT invalid KS recommendation or outcome')
        table[key] = (picks[0], picks[2], 0), [(own+r-h, r, h) for r, h in effects]
    return table


def draw(votes, weights, u):
    methods = sorted(set(votes))
    total = fsum(weights)
    cumulative = 0.0
    for method in methods:
        support = fsum(w for vote, w in zip(votes, weights, strict=True) if vote == method)
        p = (3*support/total + 1/len(methods))/4
        cumulative += p
        if cumulative > u or method == methods[-1]:
            return method, p


def replay(lessons, uniforms, lag, variant, reset):
    """Use a cut in the history instead of a feedback queue or mutable expert weights."""
    actions, logs = [], [[], [], []]
    for t, ((votes, _), u) in enumerate(zip(lessons, uniforms, strict=True)):
        if t == reset and variant != 'carry':
            logs = [[], [], []]
        resolved = t - lag - 1
        if (variant in ('learned', 'carry', 'full') and resolved >= 0
                and (variant == 'carry' or not (resolved < reset <= t))):
            earlier, scores = lessons[resolved]
            selected, probability = actions[resolved]
            for i, method in enumerate(earlier):
                if variant == 'full' or method == selected:
                    hits = scores[method][0]
                    correction = 1 if variant == 'full' else probability
                    logs[i].append((hits-8)/(128*correction))

        if variant == 'majority':
            winner = min(votes, key=lambda k: (-votes.count(k), k))
            actions.append((winner, 1))
        else:
            actions.append(draw(votes, [exp(fsum(d)) for d in logs], u))
    return [method for method, _ in actions]


def run(table, seed, mode, lag, variant):
    schedule = {'rise': ('none', 'all'), 'fall': ('all', 'none')}.get(mode, (mode, mode))
    reset = 6 if schedule[0] != schedule[1] else 12
    lessons = [table[seed, t, schedule[t//6]] for t in range(12)]
    path = bytearray()
    totals = [0]*4
    for rep in range(32):
        rng = Random(f'kt-{seed}-{rep}')
        chosen = replay(lessons, [rng.random() for _ in range(12)], lag, variant, reset)
        path.extend(chosen)
        # Score only after all choices have been committed, including late reports.
        for method, (votes, outcomes) in zip(chosen, lessons, strict=True):
            for i, amount in enumerate(outcomes[method]):
                totals[i] += amount
            if variant == 'full':
                totals[3] += 16*(len(set(votes))-1)
    return dict(seed=seed, mode=mode, lag=lag, variant=variant,
                path=sha256(path).hexdigest(), totals=totals)


def expected(folder):
    raw = (Path(folder)/'ks.json').read_bytes()
    table = inputs(raw)
    runs = [run(table, *args) for args in product(SEEDS, MODES, (0, 2), VARIANTS)]
    return dict(schema='vw-bandit-1', published=0, ks=sha256(raw).hexdigest(), runs=runs)


def verify(raw, result):
    if raw != wire(result):
        raise ValueError('KT source, decision path, cost or effect mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kt.py RECORD DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KT OK: 800 runs, 25600 histories, 307200 decisions')
