"""Independent delayed window audits for learned source invitations."""
from collections import Counter
import json
from random import Random
from time import perf_counter

import numpy as np

from lineage11r import compare, digest, encode, main, memory_kib, protected, require
from trial_source11r import stream
from vibeweights.advice11r import Router as ProxyRouter
from vibeweights.advice11s import Router as FutureRouter
from vibeweights.course11r import inputs

MODES = ('future', 'learned', 'disagree', 'always', 'never')
COST = .04
WINDOW = 8


def forecasts(seed, live, spec, events):
    # Import lazily so synthetic unit tests do not require the private host.
    from host11s import bank
    models, norm, lessons = bank(seed, live, spec)
    require(len(models) == 20, 'wrong model bank size')
    x = inputs([e[0] for e in events], norm)
    order = list(range(len(models)))
    Random(f'r/{seed}/anonymous').shuffle(order)
    predictions = np.stack([models[j].predict(x) for j in order], axis=1).tolist()
    return predictions, order, lessons


def play(mode, events, predictions, order, *, start=None, omit=None, stop=None):
    if start is None:
        router = FutureRouter(len(order), cost=COST) if mode == 'future' else ProxyRouter(len(order), mode, COST)
        pending, begin, previous = [], 0, None
    else:
        state, pending, begin, previous = json.loads(start)
        router = (FutureRouter if mode == 'future' else ProxyRouter).restore(state)
        require(router.mode == mode, 'wrong policy')
    trace, stats = [], Counter()
    end = len(events) if stop is None else stop
    for i in range(begin, end):
        # At i=start+9, all nine independently audited labels are available.
        if pending and pending[0][0]+9 == i:
            j, errors, chosen = pending.pop(0)
            if omit is None or not j <= omit <= j+WINDOW:
                if mode == 'future':
                    future = [(predictions[k], events[k][1], events[k][2])
                              for k in range(j+1, j+WINDOW+1)]
                    gain = router.feedback_window(errors, predictions[j], events[j][1], events[j][2], future)
                    stats.update(delayed_gains=gain, helped=int(gain > 0), hurt=int(gain < 0))
                elif mode == 'learned':
                    router.feedback(predictions[j], events[j][1], chosen, events[j][2])
                stats['audit_windows'] += 1
                stats['audits'] += WINDOW+1
        if i == omit:
            continue
        pick = router.pick()
        votes = predictions[i]
        _, report, actual, transition, world = events[i]
        if i % 16 == 0:
            pending.append([i, router.state()['errors'], pick])
        ask = router.ask(votes, report)
        router.observe(votes, report, actual if ask else None)
        def right(index):
            return tuple(int(p >= .5) for p in votes[index]) == actual
        hit = right(pick)
        switch = previous is not None and previous[1] != pick
        # A harmful unnecessary switch: same hidden world as previous decision,
        # previous model would be correct now and the newly selected one wrong.
        stable_unnecessary = bool(switch and events[previous[0]][4] == world
                                  and right(previous[1]) and not hit)
        stats.update(hits=int(hit), paid=int(ask), wrong=int(report != actual),
                     missed=int(not ask and report != actual),
                     unnecessary=int(ask and report == actual),
                     last=int(right(order.index(len(order)-1))),
                     early=int(transition and hit), transitions=int(transition),
                     last_early=int(transition and right(order.index(len(order)-1))),
                     switches=int(switch), stable_unnecessary_switches=int(stable_unnecessary))
        trace.append((i, pick, ask))
        previous = [i, pick]
    for field in ('hits', 'paid', 'audits', 'audit_windows', 'wrong', 'missed',
                  'unnecessary', 'last', 'early', 'transitions', 'last_early',
                  'switches', 'stable_unnecessary_switches'):
        stats[field] += 0
    if mode == 'future':
        stats['delayed_gains'] += 0
    stats['net'] = 100*stats['hits']-4*stats['paid']
    return encode([router.state(), pending, end, previous]), trace, stats


def replay(events, predictions, order, original, path):
    first, prefix, _ = play('future', events, predictions, order, stop=65)
    require(json.loads(first)[1], 'restart lacks pending branch')
    resumed, suffix, _ = play('future', events, predictions, order, start=first)
    require(resumed == original and prefix+suffix == path, 'delayed restart drift')
    omit = next(i for i in range(80, min(len(events), 512), 16) if events[i][1] != events[i][2])
    revised, changes, _ = play('future', events, predictions, order, start=first, omit=omit)
    clean, independent, _ = play('future', events, predictions, order, omit=omit)
    require(revised == clean != original and prefix+changes == independent, 'source withdrawal drift')
    require(json.loads(clean)[0]['audits'] == (len(events)+15)//16-1, 'stale branch audit')
    orig = {i: (p, a) for i, p, a in path}
    changed = sum(orig[i] != (p, a) for i, p, a in changes if i > omit)
    return dict(restart=True, withdrawal=True, removed=omit, changed=changed,
                downstream=len(events)-omit-1)


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        events = stream(seed+10000)
        t = perf_counter()
        predictions, order, lessons = forecasts(seed, live, spec, events)
        costs['bank'] = perf_counter()-t
        for mode in MODES:
            t = perf_counter()
            saved, path, stats = play(mode, events, predictions, order)
            costs[mode] = perf_counter()-t
            require(stats['audits'] == 576 and stats['audit_windows'] == 64
                    and stats['transitions'] == 120, 'source budget')
            result[mode] = dict(stats)
            if mode == 'future':
                proof.update(replay(events, predictions, order, saved, path))
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, stream=digest(events), arms=result), costs


def contrasts(rows):
    result = {'future-'+b: compare(rows, lambda r, b=b: r['arms']['future']['net']-r['arms'][b]['net'])
              for b in MODES[1:]}
    result['invitation'] = compare(rows, lambda r: r['arms']['future']['hits']-r['arms']['future']['last'])
    return result


if __name__ == '__main__':
    main(run, contrasts)
