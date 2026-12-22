"""Replay and decompose PT11AD on sealed snapshots, one task per private copy."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import json
import sys
from time import perf_counter
import numpy as np

from course11ad import SEEDS, COUNT, protected, rebuild_ac, encode, digest, require, memory_kib
from lineage11ac import DATA
from train11ad import read, Teacher
from challenges11ae import draw, text
from retention11ae import audit
from vibeweights.block11ae import study, expand, extend, apply, INDEX
from vibeweights.learning11ac import lesson

ARMS = ('start', 'repeat', 'broad')
MODES = ('active', 'fixed96', 'fixed', 'wide')


def paid(y):
    log = []

    def reply(ids):
        require(len(set(ids)) == len(ids) and 0 <= min(ids) <= max(ids) < len(y)
                and not set(log).intersection(ids), 'repeated or invalid evidence')
        log.extend(ids)
        return y[ids].tolist()
    return reply, log


def check(log, e):
    require(log == e['queries']+list(range(64, 80))+e['train']+list(range(240, 272))
            and len(e['queries']) == 12 and max(e['queries']) < 64 and len(e['train']) == 96
            and min(e['train']) >= 80 and max(e['train']) < 240, 'wrong payment')


def score(e, p, x, y):
    """Test labels first used here. Return stage hits and paired changes."""
    options = e['options']
    provisional = p[:, e['pick']] if e['link'] is None else apply(e['link'], x, p)
    predictions = [apply(v, x, p) for v in options]+[provisional]
    correct = (np.array(predictions) >= .5) == y
    hits = correct.sum(axis=1).tolist()
    prior = int(((p[:, e['pre']] >= .5) == y).sum())
    i = e['choice']
    lost = int((correct[-1] & ~correct[i]).sum())
    gained = int((~correct[-1] & correct[i]).sum())
    spec = options[i] if i >= 0 else e['link']
    return dict(pre=e['pre'], pick=e['pick'], carry=e['carry'], errors=e['errors'],
                queries=e['queries'], train=e['train'], choice=i, fit=e['fit'],
                provisional=e['link']['kind'] if e['link'] else 'stock',
                route=spec['kind'] if spec else 'stock',
                sources=[v.get('source') for v in options],
                kinds=[v['kind'] for v in options], pool=hits[:-1],
                hits=[prior, hits[-1], hits[-1], hits[e['fit']], hits[i]],
                ceiling=max(hits), lost=lost, gained=gained)


def verify(t, state, prompt, x, old, y, after, e):
    replica = dict(state, paths=list(state['paths']))
    reply, log = paid(y)
    event = lesson(replica, 'active', t.seed, INDEX, prompt, x, old, t.rules, reply)
    check(log, e)
    require(replica == after and event['pick'] == e['pick'] and event['pre'] == e['pre']
            and event['selected'] == (e['options'][e['choice']] if e['choice'] >= 0 else e['link']),
            'instrumentation drift')


def diagnose(t, snap, task, expected, times):
    state = snap['state']
    prompt = text(t, task)
    x, old, y = draw(t, task, 272, f'final/{task}/learn/0', True)
    xx, pp, yy = draw(t, task, 128, f'final/{task}/test')
    p = extend(xx, pp, state['paths'])
    result = dict(task=task, n=p.shape[1], inputs=digest([x.tolist(), y.tolist()]))
    for mode in MODES:
        reply, log = paid(y)
        tick = perf_counter()
        after, e = study(state, t.seed, prompt, x, old, t.rules, reply,
                         mode if mode != 'wide' else 'active', expand if mode == 'wide' else None)
        times[mode] += perf_counter()-tick
        check(log, e)
        r = score(e, p, xx, yy)
        result[mode] = r
        if mode == 'active':
            verify(t, state, prompt, x, old, y, after, e)
            require(r['hits'][:2]+r['hits'][-1:] == expected['hits'][:3], 'PT11AD drift')
            result['offers'] = e['offers']
            result['audit'] = audit(t, state, after, snap['origins'])
        elif mode == 'wide':
            a = result['active']
            require(r['train'] == a['train'] and r['queries'] == a['queries']
                    and r['pool'][:e['width']] == a['pool'] and e['original'] == a['choice'],
                    'unequal comparison')
        else:
            require(e['train'] == list(range(80, 176)) and
                    e['queries'] == (result['active']['queries'] if mode == 'fixed96'
                                     else list(range(12))), 'different fixed examples')
    return result


def run(seed, parents, course):
    tick = perf_counter()
    i = SEEDS.index(seed)
    row = json.loads((DATA/'long11ad'/f'group{i//4}.json').read_text())[i%4]
    with protected(seed, parents) as (live, _, _, _, proof):
        base, stock, s, births, origin = rebuild_ac(seed, live)
        t = Teacher(seed, base, stock)
        frozen_base = digest([base.state(), stock])
        require(row['seed'] == seed and origin == row['origin'], 'wrong starting learner')
        arms, times = {}, {}
        for arm in ARMS:
            ticks = times[arm] = dict.fromkeys(MODES, 0.)
            seal = row['snapshots'][arm]
            j = 0 if arm == 'start' else COUNT
            snap = read(course/str(seed), [seed, arm, j, origin], seal[-1] if j else seal)
            if not j:
                require(snap == dict(state=s, origins=births, history=[]), 'different origin')
            frozen = digest(snap)
            arms[arm] = [diagnose(t, snap, k, row['arms'][arm]['final'][k-52], ticks)
                         for k in range(52, 60)]
            require(frozen == digest(snap), 'changed snapshot')
        require(frozen_base == digest([base.state(), stock]), 'prior drift')
        for trio in zip(*arms.values()):
            require(len({v['inputs'] for v in trio}) == 1, 'different panels')
    require(proof == row['proof'], 'different protection')
    times.update(seconds=perf_counter()-tick, peak=memory_kib())
    return dict(seed=seed, proof=proof, arms=arms), times


def write(seed, parents, course, out):
    row, times = run(seed, parents, course)
    (out/f'{seed}.json').write_text(encode(row))
    (out/f'{seed}.time').write_text(encode(times))
    print('diagnosed', seed, times['seconds'], flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        list(pool.map(partial(write, parents=Path(sys.argv[1]), course=Path(sys.argv[2]),
                              out=Path(sys.argv[3])), SEEDS))
