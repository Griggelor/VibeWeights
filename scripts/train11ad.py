"""Run the preregistered course without consulting a single evaluation outcome."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys
from time import perf_counter

from course11ad import (COUNT, STEP, SEEDS, digest, encode, require, memory_kib, protected,
                        rebuild_ac, lesson)
from teaching11ad import Teacher, order, phrase

ARMS = ('repeat', 'broad')


def save(folder, key, snap):
    body = encode([key, snap])
    seal = digest(body)
    f = folder/f'{key[1]}-{key[2]}.json'
    f.write_text(body, encoding='utf-8')
    return seal


def read(folder, key, seal):
    body = (folder/f'{key[1]}-{key[2]}.json').read_text(encoding='utf-8')
    require(digest(body) == seal, 'damaged snapshot')
    recorded, snap = json.loads(body)
    require(recorded == key and len(snap['origins']) == len(snap['state']['paths']),
            'wrong lineage or missing origins')
    return snap


def lesson_step(t, snap, j, task):
    x, p, y = t.draw(task, 272, f'teach/{j}', True)
    ids = []
    def reply(indices):
        require(min(indices) >= 0 and max(indices) < 272 and len(set(indices)) == len(indices)
                and not set(ids).intersection(indices), 'question boundary')
        ids.extend(indices)
        return y[indices].tolist()
    state = snap['state']
    text = phrase(t.names[task], j)
    e = lesson(state, 'active', t.seed, j+48, text, x, p, t.rules, reply)
    require(len(ids) == 28+128*e['block'] and len(e['queries']) == 12 and
            max(e['queries']) < 64 and len(e['train']) == 96*e['block'], 'answer drift')
    if e['added']:
        snap['origins'].append(task)
    # The source record permits regeneration, includes confirmations and later study.
    snap['history'].append([j, task, e['pre'], e['pick'], e['queries'], e['train'],
                            digest([text, ids, y[ids].tolist()]), e['added']])


def advance(t, snap, tasks, start, stop, omit=None):
    for j in range(start, stop):
        if j != omit:
            lesson_step(t, snap, j, tasks[j])
        if j % 96 == 95:
            require(memory_kib() < 1048576, 'resource stop')
    return snap


def run(seed, parents, root):
    start = perf_counter()
    folder = root/str(seed)
    folder.mkdir(parents=True, exist_ok=True)
    with protected(seed, parents) as (live, _, _, _, proof):
        base, stock, s, births, origin = rebuild_ac(seed, live)
        t = Teacher(seed, base, stock)
        fixed = digest([base.state(), stock])
        snap = dict(state=s, origins=births, history=[])
        initial = [seed, 'start', 0, origin]
        first = save(folder, initial, snap)
        record = dict(start=first)
        times = {}
        for arm in ARMS:
            tick = perf_counter()
            tasks = list(order(seed, arm))
            require(len(tasks) == COUNT and max(tasks) < 44, 'schedule')
            snap = read(folder, initial, first)
            seals = []
            for j in range(0, COUNT, STEP):
                advance(t, snap, tasks, j, j+STEP)
                rows = snap['history'][j:j+STEP]
                require(sum(bool(v[5]) for v in rows) == 16, 'wrong block count')
                key = [seed, arm, j+STEP, origin]
                seal = save(folder, key, snap)
                seals.append(seal)
                snap = read(folder, key, seal)
            record[arm] = seals
            times[arm] = perf_counter()-tick
        require(fixed == digest([base.state(), stock]), 'prior drift')
    result = dict(seed=seed, origin=origin, snapshots=record, frozen=fixed, proof=proof)
    (folder/'record.json').write_text(encode(result))
    (folder/'time.json').write_text(encode(dict(**times, total=perf_counter()-start, peak=memory_kib())))
    return seed


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for seed in pool.map(partial(run, parents=Path(sys.argv[1]), root=Path(sys.argv[2])), SEEDS):
            print('PT11AD saved', seed, flush=True)

