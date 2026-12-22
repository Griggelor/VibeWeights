"""Blind, prequential invitations with optional verification and delayed audits."""
from collections import Counter
import json
from random import Random
from time import perf_counter

import numpy as np

from lineage11r import compare, digest, encode, main, memory_kib, protected, require
from materials11r import FAMILIES, ORDER, course, transformed, rows
from vibeweights.advice11r import Router
from vibeweights.course11r import Model, advance, inputs

MODES = ('learned', 'always', 'disagree', 'never')
COST = .04


def stream(seed):
    rng = Random(f'r/{seed}/sources')
    events = []
    previous = None
    offsets = [0]+[64*i+rng.randint(-12, 12) for i in range(1, 16)]+[1024]
    for i, (start, end) in enumerate(zip(offsets, offsets[1:])):
        world = rng.choice([w for w in FAMILIES if w != previous])
        previous = world
        unreliable = rng.random() < .5
        examples = rows(f'r/{seed}/part/{i}', world, 'stream', end-start)
        chosen = [rng.choice(examples[j:j+2]) for j in range(0, len(examples), 2)]
        rng.shuffle(chosen)
        for j, (x, y) in enumerate(chosen):
            noise = rng.random() < (.30 if unreliable else .02)
            report = (1-y[0], y[1]) if noise else y
            events.append((x, report, y, i > 0 and j < 8, world))
    require(len(events) == 1024, 'wrong stream length')
    return events


def forecasts(seed, live, spec, events):
    raw, norm, lessons = course(seed, live, spec)
    data = transformed(raw, norm, 'pair')
    x = inputs([e[0] for e in events], norm)
    net = Model(seed)
    bank = []
    for i in range(len(ORDER)):
        net, _ = advance(net, 'pair', seed, i, data)
        bank.append(net.predict(x))
    order = list(range(len(bank)))
    Random(f'r/{seed}/anonymous').shuffle(order)
    predictions = np.stack([bank[j] for j in order], axis=1).tolist()
    return predictions, order, lessons


def play(mode, events, predictions, order, *, start=None, omit=None, stop=None):
    if start is None:
        router, pending, begin = Router(len(order), mode, COST), [], 0
    else:
        state, pending, begin = json.loads(start)
        router = Router.restore(state)
        require(router.mode == mode, 'wrong policy')
    trace, stats = [], Counter()
    end = stop if stop is not None else len(events)
    for i in range(begin, end):
        # The host retains verified labels. Pending entries store only an
        # event reference and the historical choice, including across restart.
        if pending and pending[0][0]+9 == i:
            j, old = pending.pop(0)
            router.feedback(predictions[j], events[j][1], old, events[j][2])
            stats['audits'] += 1
        if i == omit:
            continue
        pick = router.pick()
        votes = predictions[i]
        _, reported, actual, transition, world = events[i]
        ask = router.ask(votes, reported)
        router.observe(votes, reported, actual if ask else None)
        if i % 4 == 0:
            pending.append([i, pick])
        def right(index):
            return tuple(int(p >= .5) for p in votes[index]) == actual
        hit = right(pick)
        stats.update(hits=int(hit), paid=int(ask), wrong=int(reported != actual),
                     missed=int(not ask and reported != actual),
                     unnecessary=int(ask and reported == actual),
                     last=int(right(order.index(len(order)-1))),
                     early=int(transition and hit), transitions=int(transition),
                     last_early=int(transition and right(order.index(len(order)-1))),
                     family=int(ORDER[order[pick]] == world),
                     switches=int(i > 0 and trace and trace[-1][1] != pick) if trace else 0)
        trace.append((i, pick, ask))
    if end == len(events):
        for j, old in pending:
            router.feedback(predictions[j], events[j][1], old, events[j][2])
            stats['audits'] += 1
        pending = []
    # One unit here is a hundredth of a correct joint prediction.
    stats['net'] = 100*stats['hits']-round(100*COST)*stats['paid']
    return encode([router.state(), pending, end]), trace, stats


def replay(events, predictions, order, original, path):
    def run(**kwargs):
        return play('learned', events, predictions, order, **kwargs)
    first, prefix, _ = run(stop=64)
    resumed, suffix, _ = run(start=first)
    require(resumed == original and prefix+suffix == path, 'delayed restart drift')
    # Remove an audited unreliable report early in the stream. Its pending audit
    # and every dependent decision are rebuilt. No substitute report is supplied.
    omit = next(i for i in range(64, 512, 4) if events[i][1] != events[i][2])
    revised, changes, _ = run(start=first, omit=omit)
    clean, independent, _ = run(omit=omit)
    require(revised == clean != original and prefix+changes == independent, 'source withdrawal')
    require(json.loads(clean)[0]['audits'] == 255, 'stale audit')
    return dict(restart=True, withdrawal=True, removed=omit,
                changed=sum(path[i][1:] != (pick, ask) for i, pick, ask in changes if i > omit),
                downstream=len(events)-omit-1)


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        events = stream(seed)
        t = perf_counter()
        predictions, order, lessons = forecasts(seed, live, spec, events)
        costs['bank'] = perf_counter()-t
        for mode in MODES:
            t = perf_counter()
            saved, path, stats = play(mode, events, predictions, order)
            costs[mode] = perf_counter()-t
            require(stats['audits'] == 256 and stats['transitions'] == 120, 'source budget')
            result[mode] = stats
            if mode == 'learned':
                proof.update(replay(events, predictions, order, saved, path))
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, stream=digest(events), arms=result), costs


def contrasts(rows):
    results = {'learned-'+b: compare(rows, lambda r: r['arms']['learned']['net']-r['arms'][b]['net'])
               for b in MODES[1:]}
    results['invitation'] = compare(rows, lambda r: r['arms']['learned']['hits']-r['arms']['learned']['last'])
    return results


if __name__ == '__main__':
    main(run, contrasts)
