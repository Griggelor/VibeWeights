"""Evaluate the sealed PT11AD course records. Does not select a checkpoint."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import json
from pathlib import Path
import sys
from time import perf_counter
from train11ad import ARMS, advance, read, order, Teacher
from course11ad import (COUNT, STEP, SEEDS, digest, encode, require, memory_kib, protected,
                        rebuild_ac)
from exam11ad import checkpoint, final_exam
from vibeweights.dream11ad import inspect


def verify(t, arm, load):
    # Compare continuation across a real checkpoint to uninterrupted execution.
    tasks = list(order(t.seed, arm))
    start = COUNT-2*STEP
    split = COUNT-STEP
    before = load(start)
    advance(t, before, tasks, start, split)
    resumed = load(split)
    require(before == resumed, 'prefix drift')
    actual = load(COUNT)
    uninterrupted = advance(t, before, tasks, split, COUNT)
    require(actual == uninterrupted, 'restart drift')
    paid = [e for e in actual['history'][split:split+48] if e[5]]
    omit = next((e[0] for e in paid if e[-1]), paid[0][0])
    clean = advance(t, load(start), tasks, start, COUNT, omit)
    withdrawal = advance(t, resumed, tasks, split, COUNT, omit)
    require(clean == withdrawal and clean != actual and
            [e[0] for e in clean['history']] == [i for i in range(COUNT) if i != omit], 'bad withdrawal')
    revised = {e[0]:e for e in clean['history']}
    require(actual['history'][omit][6] not in {e[6] for e in revised.values()}, 'retained source')
    return dict(restart=True, withdrawal=True, removed=omit, added=actual['history'][omit][-1],
                changed=sum(e[4]!=revised[e[0]][4] for e in actual['history'][omit+1:]),
                revised=digest(clean), state_changed=actual['state']!=clean['state'])


def dream(t, snap):
    state = snap['state']
    before = digest(snap)
    def draw(task, n, key):
        return t.draw(task, n, 'dream/'+key)
    texts = [(k,t.names[k]) for k in range(44) if not 16 <= k < 20]
    d = inspect(state, snap['origins'], draw, texts)
    require(before == digest(snap), 'dream mutation')
    # Preserve the individual panels and the identities of the compared paths.
    d.pop('proposal')
    return d


def run(seed, parents, root):
    tick = perf_counter()
    folder = root/str(seed)
    record = json.loads((folder/'record.json').read_text())
    with protected(seed, parents) as (live, _, _, _, proof):
        base, stock, s, origins, origin = rebuild_ac(seed, live)
        t = Teacher(seed, base, stock)
        require(record['seed']==seed and origin==record['origin']
                and digest([base.state(), stock])==record['frozen'], 'start mismatch')
        def load(arm, j):
            seal = record['snapshots'][arm][j//STEP-1] if j else record['snapshots']['start']
            return read(folder, [seed, arm, j, origin], seal)
        start = load('start', 0)
        require(start == dict(state=s, origins=origins, history=[]), 'different initial state')
        results = dict(start=dict(curve=[checkpoint(t,s,0)], final=final_exam(t,s)))
        for arm in ARMS:
            curve = []
            for j in range(STEP, COUNT+1, STEP):
                snap = load(arm, j)
                curve.append(checkpoint(t, snap['state'], j))
            log = snap['history']
            require([e[0] for e in log] == list(range(COUNT))
                    and [e[1] for e in log] == list(order(seed,arm)), 'wrong curriculum')
            require(snap['origins'] == origins+[e[1] for e in log if e[-1]], 'missing origin')
            paths = snap['state']['paths']
            require(paths[:len(origins)] == s['paths'], 'changed earlier private paths')
            new = paths[len(origins):]
            audits = verify(t, arm, lambda j:load(arm,j))
            results[arm] = dict(curve=curve, final=final_exam(t,snap['state']), dream=dream(t,snap),
                                proof=audits, blocks=sum(bool(e[5]) for e in log),
                                kinds=dict(Counter(v['kind'] for v in new)),
                                reuse=sum(v.get('source',-1) >= len(stock)+2+len(origins) for v in new),
                                state=digest(snap['state']), journal=digest(log),
                                archive_bytes=len(encode(snap).encode()))
        require(digest([base.state(),stock]) == record['frozen'], 'stock modified')
    require(record['proof'] == proof and proof['core_checked']==1024 and proof['private_checked']==256,
            'protection')
    require(memory_kib()<1048576,'resource stop')
    return dict(seed=seed, origin=origin, snapshots=record['snapshots'], arms=results, proof=proof), dict(
        seconds=perf_counter()-tick, peak=memory_kib())


def one(args):
    parents, root, seed = args
    row, timing = run(seed, parents, root)
    folder = root/str(seed)
    (folder/'result.json').write_text(encode(row))
    (folder/'eval.json').write_text(encode(timing))
    return seed


if __name__ == '__main__':
    parents, root = map(Path, sys.argv[1:3])
    seeds = [int(v) for v in sys.argv[4:]] or SEEDS
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for seed in pool.map(one, [(parents, root, k) for k in seeds]):
            print('PT11AD checked', seed, flush=True)

