"""Reproduce the two PT11AE decisions and locate the language-access losses."""
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from lineage11ae import FRESH, initial, sealed
from diagnose11ae import (COUNT, read, require, encode, digest, text, draw, paid, check, study,
                          expand, extend, apply, DATA, memory_kib)
from pause11ae import intervene
from teaching11ad import phrase, tokens, VERBS
from vibeweights.lesson11ab import Reader


def cue(prompt, replace):
    words = tokens(prompt)[:2]
    verb = next(w for w in words if w in VERBS)
    place = next(w for w in words if w != verb)
    return ('Anderswo' if replace == 'place' else place)+' '+('handle' if replace == 'verb' else verb)


def panel(prompt, state, p, y, route, direct, n):
    reader = Reader(state['reader'])
    def risks(s):
        return reader.risk(s, p.shape[1]).round(12)
    loss = risks(prompt)
    order = np.argsort(loss, kind='stable').tolist()
    i = order[0]
    hits = ((p >= .5) == y[:, None]).sum(axis=0)
    require(np.array_equal(loss, risks(phrase(prompt, 1))), 'paraphrase drift')
    return dict(pick=i, hits=int(hits[i]), rank=order.index(route)+1 if route is not None else None,
                no_place=int(hits[risks(cue(prompt, 'place')).argmin()]),
                no_verb=int(hits[risks(cue(prompt, 'verb')).argmin()]),
                older_equal=int((hits[:n] == direct).sum()),
                older_better=int((hits[:n] > direct).sum()),
                same_old=bool(i < n and hits[i] == direct))


def trace(t, before, previous):
    task = previous['task']
    prompt = text(t, task)
    x, old, y = draw(t, task, 272, f'confirm/{task}/learn', True)
    xx, pp, yy = draw(t, task, 128, f'pause/{task}/test')
    record = dict(task=task)
    for mode in ('active', 'wide'):
        reply, log = paid(y)
        after, e = study(before, t.seed, prompt, x, old, t.rules, reply,
                         extra=expand if mode == 'wide' else None)
        check(log, e)
        ref = previous[mode]
        z = ref['pause']
        n = e['n']
        added = len(after['paths']) > len(before['paths'])
        require(ref['choice'] == e['choice'] and ref['queries'] == e['queries']
                and ref['train'] == e['train'] and z['admitted'] == added, 'wrong block')
        if mode == 'active':
            first = after
            later = intervene(t, after)
        elif first != after:
            later = intervene(t, after)
        require(digest(later['history']) == z['history'], 'wrong pause')
        p = extend(xx, pp, later['state']['paths'])
        width = n+int(added)
        route = n if added else e['pick'] if e['link'] is None else None
        pred = p[:, route] if route is not None else apply(e['link'], xx, p)
        direct = int(((pred >= .5) == yy).sum())
        require(direct == z['direct'], 'wrong direct call')
        now = panel(prompt, after, p[:, :width], yy, route, direct, n)
        end = panel(prompt, later['state'], p, yy, route, direct, n)
        require([now['pick'], now['hits']] == z['immediate'] and
                [end['pick'], end['hits']] == z['later'], 'retrieval drift')
        # All existing outputs and the new one received just these 16 checks in Reader.learn.
        ids = list(range(64, 80))+list(range(240, 272))
        evidence = extend(x[ids], old[ids], after['paths'])
        ranks = []
        for sl in (slice(16), slice(16, 48), slice(48)):
            err = ((evidence[sl]-y[ids][sl, None])**2).mean(axis=0)
            ranks.append(int((err.round(12) < err[route].round(12)).sum())+1 if added else None)
        record[mode] = dict(admitted=added, direct=direct, route=route, now=now, end=end,
                            evidence_ranks=ranks, n=n)
    return record


def run(seed, folder):
    start = perf_counter()
    i = FRESH.index(seed)
    ref = json.loads((DATA/'block11ae'/f'confirm{i//4}.json').read_text())[i%4]
    with sealed(seed, folder, ref['lineage']) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        require(origin == ref['origin'] and ref['seed'] == seed, 'wrong origin')
        state = read(folder/str(seed), [seed, 'broad', COUNT, origin], ref['seal'])['state']
        frozen = digest(state)
        rows = [trace(t, state, old) for old in ref['arms']['broad']]
        require(digest(state) == frozen and digest([t.base.state(), t.stock]) == ref['frozen'],
                'altered original')
    require(proof == ref['proof'], 'protection drift')
    return dict(seed=seed, proof=proof, tasks=rows), dict(seconds=perf_counter()-start, peak=memory_kib())


def write(seed, folder, out):
    row, times = run(seed, folder)
    (out/f'{seed}.json').write_text(encode(row))
    (out/f'{seed}.time').write_text(encode(times))
    print('diagnosed', seed, times['seconds'], flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        list(pool.map(partial(write, folder=Path(sys.argv[1]), out=Path(sys.argv[2])), FRESH))
