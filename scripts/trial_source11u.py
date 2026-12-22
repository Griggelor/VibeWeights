"""Compare paid, nonoverlapping consequence audits with no audit expense.

An audit is committed before the current decision, delivers 25 independently
purchased confirmations after its last event, and never changes routing history.
Confirmation requests and audit confirmations are charged separately.
"""
from collections import Counter
import json
from random import Random
from time import perf_counter

import numpy as np

from lineage11u import compare, digest, encode, main, memory_kib, protected, require
from trial_source11r import stream
from vibeweights.course11r import inputs
from vibeweights.advice11r import Router as Base
from vibeweights.advice11t import Router

MODES = ('full', 'sparse', 'adaptive', 'never', 'disagree', 'uncertainty')
COST, WINDOW = .04, 25


def forecasts(seed, live, spec, events):
    from host11u import bank
    models, norm, lessons = bank(seed, live, spec)
    require(len(models) == 20, 'wrong model bank size')
    x = inputs([e[0] for e in events], norm)
    order = list(range(len(models)))
    Random(f'r/{seed}/anonymous').shuffle(order)
    before = [m.state() for m in models]
    predictions = np.stack([models[j].predict(x) for j in order], axis=1).tolist()
    require(before == [m.state() for m in models], 'changed archive')
    parameter_bytes = sum(a.nbytes for m in models for a in m.params.values())
    return predictions, order, lessons, parameter_bytes


def play(mode, events, predictions, order, *, start=None, omit=None, stop=None):
    if mode not in MODES:
        raise ValueError('invalid mode')
    learned = mode in ('full', 'sparse', 'adaptive')
    if start is None:
        router = Router(len(order), 'combined', COST) if learned else Base(len(order), 'never' if mode == 'uncertainty' else mode, COST)
        pending, begin, previous = None, 0, None
    else:
        saved_mode, state, pending, begin, previous = json.loads(start)
        require(saved_mode == mode, 'wrong policy')
        router = Router.restore(state) if learned else Base.restore(state)
    trace, stats = [], Counter()
    end = len(events) if stop is None else stop
    for i in range(begin, end):
        if pending is not None and pending[0]+WINDOW == i:
            j, errors = pending
            if omit is None or not j <= omit < j+WINDOW:
                future = [(predictions[k], events[k][1], events[k][2]) for k in range(j+1, j+WINDOW)]
                gains = router.feedback_window(errors, predictions[j], events[j][1], events[j][2], future)
                for h, gain in gains.items():
                    stats[f'audit_gain_{h}'] += gain
                stats['completed_windows'] += 1
            else:
                stats['withdrawn_windows'] += 1
            pending = None
        if i == omit:
            continue
        votes = predictions[i]
        _, report, actual, transition, world = events[i]
        pick = router.pick()
        if learned and pending is None and i+WINDOW <= len(events):
            surprise = sum(abs(votes[pick][j]-report[j]) for j in range(2))/2
            schedule = (mode == 'full' and i % 25 == 0 or
                        mode == 'sparse' and i % 100 == 0 or
                        mode == 'adaptive' and surprise > .35)
            if schedule:
                pending = [i, router.state()['errors']]
                stats.update(audit_windows=1, audits=WINDOW)
        if mode == 'uncertainty':
            means = [sum(row[j] for row in votes)/len(votes) for j in range(2)]
            ask = sum(4*p*(1-p) for p in means)/2 > .75
        else:
            ask = router.ask(votes, report)
        router.observe(votes, report, actual if ask else None)
        def right(index):
            return tuple(int(p >= .5) for p in votes[index]) == tuple(actual)
        hit = right(pick)
        switch = previous is not None and previous[1] != pick
        stats.update(hits=int(hit), queries=int(ask), wrong=int(tuple(report) != tuple(actual)),
                     missed=int(not ask and tuple(report) != tuple(actual)),
                     unnecessary=int(ask and tuple(report) == tuple(actual)),
                     early=int(transition and hit), transitions=int(transition), decisions=1,
                     switches=int(switch), stable_unnecessary_switches=int(bool(switch and events[previous[0]][4] == world and right(previous[1]) and not hit)))
        trace.append((i, pick, ask, hit, bool(transition)))
        previous = [i, pick]
    # Deliver a window ending at stream boundary; no decision can use its feedback.
    if end == len(events) and pending is not None and pending[0]+WINDOW == end:
        j, errors = pending
        if omit is None or not j <= omit < j+WINDOW:
            future = [(predictions[k], events[k][1], events[k][2]) for k in range(j+1, j+WINDOW)]
            gains = router.feedback_window(errors, predictions[j], events[j][1], events[j][2], future)
            for h, gain in gains.items():
                stats[f'audit_gain_{h}'] += gain
            stats['completed_windows'] += 1
        else:
            stats['withdrawn_windows'] += 1
        pending = None
    for key in ('hits', 'queries', 'audits', 'audit_windows', 'completed_windows', 'withdrawn_windows', 'wrong', 'missed', 'unnecessary', 'early', 'transitions', 'decisions', 'switches', 'stable_unnecessary_switches'):
        stats[key] += 0
    stats['confirmation_cost'] = round(COST*(stats['queries']+stats['audits']), 2)
    stats['net'] = round(stats['hits']-stats['confirmation_cost'], 2)
    return encode([mode, router.state(), pending, end, previous]), trace, stats


def replay(events, predictions, order, original, path):
    first, prefix, _ = play('full', events, predictions, order, stop=13)
    require(json.loads(first)[2] is not None, 'restart lacks pending audit')
    resumed, suffix, _ = play('full', events, predictions, order, start=first)
    require(resumed == original and prefix+suffix == path, 'restart drift')
    omit = next((i for i in range(30, min(200, len(events))) if events[i][1] != events[i][2]), 30)
    revised, changes, _ = play('full', events, predictions, order, start=first, omit=omit)
    clean, independent, _ = play('full', events, predictions, order, omit=omit)
    require(revised == clean and prefix+changes == independent, 'withdrawal drift')
    require(json.loads(clean)[1]['audits'] < json.loads(original)[1]['audits'], 'stale audit')
    old = {row[0]: row[1:] for row in path}
    return dict(restart=True, withdrawal=True, removed=omit,
                corrupt=events[omit][1] != events[omit][2],
                changed=sum(old[row[0]] != row[1:] for row in changes if row[0] > omit),
                downstream=len(events)-omit-1)


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        events = stream(seed+30000)
        t = perf_counter()
        predictions, order, lessons, parameter_bytes = forecasts(seed, live, spec, events)
        costs['bank'] = perf_counter()-t
        for mode in MODES:
            t = perf_counter()
            saved, path, stats = play(mode, events, predictions, order)
            costs[mode] = perf_counter()-t
            require(stats['decisions'] == 1024 and stats['transitions'] == 120, 'source budget')
            require(stats['audits'] == stats['audit_windows']*WINDOW, 'audit accounting')
            if mode == 'full':
                require(stats['audit_windows'] == 40, 'full budget')
                proof.update(replay(events, predictions, order, saved, path))
            if mode == 'sparse':
                require(stats['audit_windows'] == 10, 'sparse budget')
            if mode in ('never', 'disagree', 'uncertainty'):
                require(stats['audits'] == 0, 'unexpected audits')
            stats['archive_parameter_bytes'] = parameter_bytes
            result[mode] = dict(stats)
        for mode in MODES:
            for field in ('hits', 'early', 'net'):
                result[mode]['gain_'+field] = round(result[mode][field]-result['never'][field], 2)
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, stream=digest(events), arms=result), costs


def contrasts(rows):
    pairs = [('adaptive', 'never'), ('full', 'never'), ('sparse', 'never'),
             ('adaptive', 'full'), ('adaptive', 'sparse'), ('disagree', 'never'),
             ('uncertainty', 'never')]
    return {f'{a}-{b}': compare(rows, lambda r, a=a, b=b: round(r['arms'][a]['net']-r['arms'][b]['net'], 2)) for a, b in pairs}


if __name__ == '__main__':
    main(run, contrasts)
