"""The teacher confirms only selected cases, after all forecasts are recorded."""
from collections import Counter

import numpy as np

from host11s import batch
from lineage11t import digest, require
from tasks11r import truth as prior
from tasks11t import guided, partition, truth
from vibeweights.hypotheses11t import choose, observe, predict
from vibeweights.invent11t import propose
from vibeweights.worlds11p import Composite


def programs(live, spec):
    first = live.open.model
    return [first] + ([Composite(first.model['nodes'], spec)] if spec else [])


def pool(key, w, mode, records, banned):
    history = [(x, err) for x, _, err in records]
    if mode != 'external':
        return propose(key, history, lambda x: partition(x) == 'train' and x not in banned)
    seen = {x for x, _ in history} | banned
    # Draw additional unlabeled proposals only if a previous endpoint recurs.
    choices, attempts = [], 0
    while len(choices) < 64 and attempts < 32000:
        for pair in guided(f'{key}/{attempts}', w, 'train', 64-len(choices)):
            attempts += 1
            if seen.isdisjoint(pair):
                choices.append(pair)
                seen.update(pair)
    require(len(choices) == 64, 'missing external questions')
    return choices, attempts


def lesson(seed, w, step, mode, models, net, methods, norm, journal, banned=None, omit=False):
    key = f't/{seed}/{step}'
    records = journal['records']
    blocked = set() if banned is None else banned
    if mode == 'neural':
        methods = []
    expand = journal['expand'] and mode != 'fixed'
    if step == 0:
        pairs, attempts = propose(key, [], lambda x: partition(x) == 'train', 16)
    else:
        pairs, attempts = pool(key, w, mode, records, blocked)
    xs = [x for pair in pairs for x in pair]
    votes = predict(xs, models, net, methods, norm, records, seed, expand)
    n = votes.shape[1]
    votes = votes.reshape(-1, 2, n, 2).transpose(0, 2, 1, 3)
    if step:
        chosen, seats = choose(key+'/rank', mode, votes, journal['previous'])
    else:
        chosen, seats = list(range(16)), []
    require(len(set(chosen)) == 16, 'unequal selection')
    if omit:
        blocked.update(pairs[chosen.pop(0)])
    selected = [pairs[i] for i in chosen]
    xs = [x for pair in selected for x in pair]
    require(all(partition(x) == 'train' and x not in blocked for x in xs), 'unauthorized case')
    forecasts = votes[chosen].transpose(0, 2, 1, 3).reshape(len(xs), n, 2)
    y = [truth(x, w) for x in xs]
    unanimous, shared = observe(records, forecasts, xs, y, len(models))
    journal['previous'] = [forecasts.tolist(), y]
    journal['expand'] |= shared > 0
    # Teacher-side diagnostics below never enter selection or learner state.
    other = 'bounce' if w == 'floor' else 'cap'
    flips = [a[0] != b[0] for a, b in zip(y[::2], y[1::2])]
    contrast = sum(f and all(prior(a, rule) == prior(b, rule) for rule in ('classic', other))
                   for f, (a, b) in zip(flips, selected))
    start = len(models)+1
    stats = Counter(attempts=attempts, inspected=len(pairs), predictions=2*n*len(pairs),
                    paid=len(xs), unanimous=unanimous, shared=shared, expanded=int(expand),
                    flips=sum(flips), distinguishing=contrast,
                    program_seats=sum(start <= i < start+len(methods) for i in seats),
                    extra_seats=sum(i >= start+len(methods) for i in seats))
    return batch(list(zip(xs, y)), norm), stats, digest([xs, y])


def empty():
    return dict(records=[], expand=False, previous=None)
