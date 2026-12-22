"""Evaluate the frozen intervention on fresh courses and unseen relations."""
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys
from time import perf_counter

from lineage11ae import FRESH, initial, sealed
from diagnose11ae import (COUNT, read, require, encode, digest, text, draw, paid, check, study,
                         expand, extend, score, verify, audit, memory_kib)
from pause11ae import intervene, delayed


def compare(t, snap, task, times):
    state = snap['state']
    prompt = text(t, task)
    x, old, y = draw(t, task, 272, f'confirm/{task}/learn', True)
    xx, pp, yy = draw(t, task, 128, f'confirm/{task}/test')
    p = extend(xx, pp, state['paths'])
    result = dict(task=task, n=p.shape[1], inputs=digest([x.tolist(), y.tolist()]))
    clean = None
    if task == 60:
        prior = encode(state)
        clean = (prior, digest(prior)), intervene(t, state)
    for mode in ('active', 'wide'):
        reply, log = paid(y)
        tick = perf_counter()
        after, e = study(state, t.seed, prompt, x, old, t.rules, reply,
                         extra=expand if mode == 'wide' else None)
        times[mode] += perf_counter()-tick
        check(log, e)
        r = score(e, p, xx, yy)
        if mode == 'active':
            verify(t, state, prompt, x, old, y, after, e)
            result['offers'] = e['offers']
            original = after
        else:
            a = result['active']
            require(r['train'] == a['train'] and r['queries'] == a['queries']
                    and r['pool'][:e['width']] == a['pool'] and e['original'] == a['choice'],
                    'different paid evidence or original options')
        if mode == 'wide' and after == original and e['choice'] == e['original']:
            # Identical private endpoints imply the same continuation on the same inputs.
            r.update(audit=a['audit'], pause=a['pause'])
        else:
            r.update(audit=audit(t, state, after, snap['origins']),
                     pause=delayed(t, task, state, after, e, clean))
        result[mode] = r
    return result


def run(seed, folder):
    start = perf_counter()
    target = folder/str(seed)
    record = json.loads((target/'fresh.json').read_text())
    row = record['lineage']
    require(seed in FRESH and row['m'] == seed-420, 'wrong root')
    with sealed(seed, folder, row) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        require(origin == record['origin'] and digest([t.base.state(), t.stock]) == record['frozen'],
                'wrong course')
        snap = read(target, [seed, 'broad', COUNT, origin], record['seal'])
        frozen = digest(snap)
        times = dict(active=0., wide=0.)
        rows = [compare(t, snap, k, times) for k in range(60, 68)]
        require(digest(snap) == frozen and digest([t.base.state(), t.stock]) == record['frozen'],
                'source drift')
    require(proof == record['proof'], 'protection drift')
    times.update(seconds=perf_counter()-start, peak=memory_kib())
    return dict(seed=seed, arms=dict(broad=rows), **record), times


def write(seed, folder, out):
    row, times = run(seed, folder)
    (out/f'{seed}.json').write_text(encode(row))
    (out/f'{seed}.time').write_text(encode(times))
    print('confirmed', seed, times['seconds'], flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        list(pool.map(partial(write, folder=Path(sys.argv[1]), out=Path(sys.argv[2])), FRESH))
