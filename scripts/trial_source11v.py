"""Paid individual confirmations with post-hoc isolated causal replays."""
from collections import Counter
import json
from random import Random
from time import perf_counter
from lineage11v import compare, digest, encode, main, memory_kib, protected, require
from trial_source11r import stream
from vibeweights.advice11r import Router as Base
from vibeweights.advice11v import Router

COST = .04
MODES = ('learned', 'never', 'all', 'disagree', 'random')


def forecasts(seed, live, spec, events):
    # Use this trial's host, retaining the immutable-bank check from 11u.
    import numpy as np
    from host11v import bank
    from vibeweights.course11r import inputs
    models, norm, lessons = bank(seed, live, spec)
    require(len(models) == 20, 'wrong model bank size')
    x = inputs([e[0] for e in events], norm)
    order = list(range(len(models)))
    Random(f'r/{seed}/anonymous').shuffle(order)
    before = [m.state() for m in models]
    predictions = np.stack([models[j].predict(x) for j in order], axis=1).tolist()
    require(before == [m.state() for m in models], 'changed archive')
    return predictions, order, lessons, sum(a.nbytes for m in models for a in m.params.values())


def play(mode, events, predictions, order, *, start=None, omit=None, stop=None,
         random_indices=(), suppress=None, snapshots=False):
    if mode not in MODES:
        raise ValueError('invalid mode')
    if start is None:
        router = Router(len(order), COST) if mode == 'learned' else Base(len(order), {'all':'always', 'random':'never'}.get(mode, mode), COST)
        begin = 0
    else:
        saved_mode, state, begin = json.loads(start)
        require(saved_mode == mode, 'wrong policy')
        router = Router.restore(state) if mode == 'learned' else Base.restore(state)
    end = len(events) if stop is None else stop
    trace, stats, checkpoints = [], Counter(), {}
    random_indices = set(random_indices)
    for i in range(begin, end):
        if i == omit:
            continue
        votes = predictions[i]
        _, report, actual, transition, world = events[i]
        pick = router.pick()
        ask = (i in random_indices) if mode == 'random' else router.ask(votes, report)
        if snapshots and ask:
            checkpoints[i] = encode([mode, router.state(), i])
        if i == suppress:
            ask = False
        router.observe(votes, report, actual if ask else None)
        hit = tuple(int(p >= .5) for p in votes[pick]) == tuple(actual)
        stats.update(hits=int(hit), queries=int(ask), decisions=1,
                     early=int(transition and hit), transitions=int(transition))
        trace.append((i, pick, bool(ask), bool(hit), bool(transition)))
    stats['net'] = round(stats['hits']-COST*stats['queries'], 2)
    stats['confirmation_cost'] = round(COST*stats['queries'], 2)
    return encode([mode, router.state(), end]), trace, dict(stats), checkpoints


def causal(events, predictions, order, path, checkpoints):
    queried = [row[0] for row in path if row[2] and row[0]+24 < len(events)]
    chosen = [queried[(k*len(queried))//min(8, len(queried))] for k in range(min(8, len(queried)))] if queried else []
    results = {str(h): dict(checks=0, hits=0, queries=0, net=0., transition_checks=0, transition_hits=0) for h in (1, 8, 24)}
    for i in chosen:
        _, alt, _, _ = play('learned', events, predictions, order, start=checkpoints[i], stop=i+25, suppress=i)
        actual = path[i:i+25]
        for h in (1, 8, 24):
            # Include the original query cost and all downstream query costs.
            a, b = actual[:h+1], alt[:h+1]
            dh = sum(x[3] for x in a[1:])-sum(x[3] for x in b[1:])
            dq = sum(x[2] for x in a)-sum(x[2] for x in b)
            r = results[str(h)]
            r['checks'] += 1; r['hits'] += dh; r['queries'] += dq
            r['net'] = round(r['net']+dh-COST*dq, 2)
            if any(x[4] for x in a[1:]):
                r['transition_checks'] += 1
                r['transition_hits'] += sum(x[3] for x in a[1:] if x[4])-sum(x[3] for x in b[1:] if x[4])
    return dict(selected=chosen, horizons=results)


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        events = stream(seed+40000)
        t = perf_counter(); predictions, order, lessons, size = forecasts(seed, live, spec, events); costs['bank'] = perf_counter()-t
        random_indices = ()
        for mode in MODES:
            t = perf_counter()
            state, path, stats, snapshots = play(mode, events, predictions, order, random_indices=random_indices, snapshots=mode=='learned')
            costs[mode] = perf_counter()-t
            require(stats['decisions'] == 1024 and stats['transitions'] == 120, 'source budget')
            stats['archive_parameter_bytes'] = size
            stats['final_state_bytes'] = len(state.encode('utf-8'))
            if mode == 'learned':
                stats['checkpoint_bytes'] = sum(len(v.encode('utf-8')) for v in snapshots.values())
                stats['checkpoint_count'] = len(snapshots)
            result[mode] = stats
            if mode == 'learned':
                require(stats['queries'] <= 128, 'query budget')
                random_indices = Random(f'11v/{seed}/random').sample(range(len(events)), stats['queries'])
                t = perf_counter(); impact = causal(events, predictions, order, path, snapshots); costs['causal'] = perf_counter()-t
                first, prefix, _, _ = play(mode, events, predictions, order, stop=13)
                resumed, suffix, _, _ = play(mode, events, predictions, order, start=first)
                require((resumed, prefix+suffix) == (state, path), 'restart drift')
                omitted = next(i for i, _, asked, _, _ in path if i >= 13 and asked)
                revised, suffix, _, _ = play(mode, events, predictions, order, start=first, omit=omitted)
                clean, clean_path, _, _ = play(mode, events, predictions, order, omit=omitted)
                require((revised, prefix+suffix) == (clean, clean_path), 'withdrawal drift')
                proof.update(restart=True, withdrawal=True, removed=omitted)
        require(result['random']['queries'] == result['learned']['queries'], 'random budget')
        for mode in MODES:
            for field in ('hits', 'early', 'net'):
                result[mode]['gain_'+field] = round(result[mode][field]-result['never'][field], 2)
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, stream=digest(events), arms=result, causal=impact), costs


def contrasts(rows):
    return {'learned-'+b: compare(rows, lambda r, b=b: round(r['arms']['learned']['net']-r['arms'][b]['net'], 2)) for b in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
