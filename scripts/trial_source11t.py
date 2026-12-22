"""Paid single-check consequence learning with common delayed audits."""
from collections import Counter
import json
from time import perf_counter
from random import Random

import numpy as np

from lineage11t import compare, digest, encode, main, memory_kib, protected, require
from trial_source11r import stream
from vibeweights.course11r import inputs
from vibeweights.advice11r import Router as Base
from vibeweights.advice11t import HORIZONS, Router

MODES = ('h1', 'h8', 'h24', 'combined', 'uncertainty', 'always', 'never')
COST, WINDOW, STRIDE = .04, 24, 32


def forecasts(seed, live, spec, events):
    from host11t import bank
    models, norm, lessons = bank(seed, live, spec)
    require(len(models) == 20, "wrong model bank size")
    x = inputs([e[0] for e in events], norm)
    order = list(range(len(models)))
    Random(f"r/{seed}/anonymous").shuffle(order)
    before = [m.state() for m in models]
    predictions = np.stack([models[j].predict(x) for j in order], axis=1).tolist()
    require(before == [m.state() for m in models], "changed archive")
    return predictions, order, lessons


def play(mode, events, predictions, order, *, start=None, omit=None, stop=None):
    if start is None:
        router = Router(len(order), mode, COST) if mode in HORIZONS else Base(len(order), 'never' if mode == 'uncertainty' else mode, COST)
        pending, begin, previous = [], 0, None
    else:
        state, pending, begin, previous = json.loads(start)
        router = Router.restore(state) if mode in HORIZONS else Base.restore(state)
        require(router.mode == ('never' if mode == 'uncertainty' else mode), 'wrong policy')
    trace, stats = [], Counter()
    end = len(events) if stop is None else stop
    for i in range(begin, end):
        if pending and pending[0][0]+WINDOW+1 == i:
            j, errors = pending.pop(0)
            if omit is None or not j <= omit <= j+WINDOW:
                if mode in HORIZONS:
                    future = [(predictions[k], events[k][1], events[k][2]) for k in range(j+1, j+WINDOW+1)]
                    gains = router.feedback_window(errors, predictions[j], events[j][1], events[j][2], future)
                    for h, gain in gains.items():
                        stats[f'audit_gain_{h}'] += gain
                stats.update(audit_windows=1, audits=WINDOW+1)
        if i == omit:
            continue
        pick, votes = router.pick(), predictions[i]
        _, report, actual, transition, world = events[i]
        if i % STRIDE == 0 and i+WINDOW < len(events):
            pending.append([i, router.state()['errors']])
        if mode == 'uncertainty':
            means = [sum(row[j] for row in votes)/len(votes) for j in range(2)]
            ask = sum(4*p*(1-p) for p in means)/2 > .75
        else:
            ask = router.ask(votes, report)
        router.observe(votes, report, actual if ask else None)
        right = lambda index: tuple(int(p >= .5) for p in votes[index]) == actual
        hit = right(pick)
        switch = previous is not None and previous[1] != pick
        stats.update(hits=int(hit), queries=int(ask), wrong=int(report != actual),
                     missed=int(not ask and report != actual), unnecessary=int(ask and report == actual),
                     early=int(transition and hit), transitions=int(transition),
                     switches=int(switch), stable_unnecessary_switches=int(bool(switch and events[previous[0]][4] == world and right(previous[1]) and not hit)))
        trace.append((i, pick, ask, hit, bool(transition)))
        previous = [i, pick]
    for key in ('hits', 'queries', 'audits', 'audit_windows', 'wrong', 'missed', 'unnecessary', 'early', 'transitions', 'switches', 'stable_unnecessary_switches'):
        stats[key] += 0
    stats['net'] = stats['hits']-COST*(stats['queries']+stats['audits'])
    return encode([router.state(), pending, end, previous]), trace, stats


def replay(events, predictions, order, original, path):
    first, prefix, _ = play('combined', events, predictions, order, stop=65)
    require(json.loads(first)[1], 'restart lacks pending audit')
    resumed, suffix, _ = play('combined', events, predictions, order, start=first)
    require(resumed == original and prefix+suffix == path, 'restart drift')
    candidates = range(96, min(len(events)-WINDOW, 512), STRIDE)
    omit = next((i for i in candidates if events[i][1] != events[i][2]), 96)
    revised, changes, _ = play('combined', events, predictions, order, start=first, omit=omit)
    clean, independent, _ = play('combined', events, predictions, order, omit=omit)
    require(revised == clean != original and prefix+changes == independent, 'withdrawal drift')
    require(json.loads(clean)[0]['audits'] == (len(events)-WINDOW+STRIDE-1)//STRIDE-1, 'stale audit')
    old = {row[0]: row[1:] for row in path}
    return dict(restart=True, withdrawal=True, removed=omit, corrupt=events[omit][1] != events[omit][2],
                changed=sum(old[row[0]] != row[1:] for row in changes if row[0] > omit),
                downstream=len(events)-omit-1)


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        events = stream(seed+20000)
        t = perf_counter()
        predictions, order, lessons = forecasts(seed, live, spec, events)
        costs['bank'] = perf_counter()-t
        for mode in MODES:
            t = perf_counter()
            saved, path, stats = play(mode, events, predictions, order)
            costs[mode] = perf_counter()-t
            require(stats['audits'] == 800 and stats['audit_windows'] == 32 and stats['transitions'] == 120, 'source budget')
            result[mode] = dict(stats)
            if mode == 'combined':
                proof.update(replay(events, predictions, order, saved, path))
        baseline = result['never']
        for mode in MODES:
            result[mode]['gain_hits'] = result[mode]['hits']-baseline['hits']
            result[mode]['gain_early'] = result[mode]['early']-baseline['early']
            result[mode]['gain_net'] = result[mode]['net']-baseline['net']
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, stream=digest(events), arms=result), costs


def contrasts(rows):
    return {f'{mode}-never': compare(rows, lambda r, mode=mode: round(r['arms'][mode]['gain_net'], 2)) for mode in MODES[:-1]}


if __name__ == '__main__':
    main(run, contrasts)
