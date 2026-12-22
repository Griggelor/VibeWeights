"""Private continuous instruction. Test answers are never generated in this module."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from random import Random
import json
import sys
from time import perf_counter
import numpy as np

from lineage11af import FRESH, initial, sealed
from diagnose11ae import (COUNT, read, require, encode, digest, paid, check, study, expand,
                          extend, memory_kib)
from challenges11af import draw, text
from teaching11ad import phrase, tokens
from vibeweights.learning11ac import lesson
from vibeweights.recall11af import observe

TARGETS = range(68, 76)
PHASES = (44, 16, 48, 36, 52, 24, 56, 40)
TURNS = (0, 96, *(96+192*j for j in range(1, 9)))
BEGIN = 6054


def curriculum(seed):
    rng = Random(f'af/{seed}/course')
    familiar = list(range(12))
    warm = familiar*8
    rng.shuffle(warm)
    yield from warm
    for start in PHASES:
        for _ in range(16):
            prior = [k for k in range(20, 36) if k not in range(start, start+4)]
            unit = list(range(start, start+4))+rng.sample(familiar, 4)+rng.sample(prior, 4)
            rng.shuffle(unit)
            yield from unit


def fresh(state):
    return dict(state=dict(state, paths=list(state['paths'])), full={}, checks={}, newest={}, log=[])


def feedback(book, prompt, p, y, guard, gy):
    observe(book['checks'], prompt, p, y)
    if guard is not None:
        p = np.vstack((p, guard))
        y = np.r_[y, gy]
    observe(book['full'], prompt, p, y)


def record(book, prompt, n, added, task, j, ids, y):
    if added:
        book['newest'][tokens(prompt)[2]] = n
    book['log'].append([j, task, len(ids), n, added, digest([prompt, ids, y[ids].tolist()])])


def acquire(t, book, task, position):
    prompt = text(t, task)
    x, old, y = draw(t, task, 272, f'af/learn/{task}', True)
    reply, ids = paid(y)
    before = book['state']
    after, e = study(before, t.seed, prompt, x, old, t.rules, reply,
                     extra=expand, index=6005+6*position)
    check(ids, e)
    verify = ids[12:28]+ids[-32:]
    q = extend(x[verify], old[verify], after['paths'])
    feedback(book, prompt, q[:16], y[verify[:16]], q[16:], y[verify[16:]])
    book['state'] = after
    record(book, prompt, e['n'], len(after['paths']) > len(before['paths']), task,
           position-8, ids, y)


def step(t, book, task, j):
    x, old, y = t.draw(task, 272, f'af/course/{j}', True)
    prompt = phrase(t.names[task], j)
    reply, ids = paid(y)
    def observer(*args):
        feedback(book, prompt, *args)
    e = lesson(book['state'], 'active', t.seed, BEGIN+j, prompt, x, old, t.rules, reply,
               observe=observer)
    require(len(ids) == 28+128*e['block'] and len(e['queries']) == 12, 'invalid billing')
    record(book, prompt, e['n'], e['added'], task, j, ids, y)


def restore(target, turn, seal):
    body = (target/f'turn{turn}.json').read_text()
    require(digest(body) == seal, 'corrupt checkpoint')
    return json.loads(body)


def train(seed, folder):
    start = perf_counter()
    target = folder/str(seed)
    record0 = json.loads((target/'fresh.json').read_text())
    row = record0['lineage']
    require(seed in FRESH and row['m'] == seed-420, 'wrong root')
    with sealed(seed, folder, row) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        require(origin == record0['origin'], 'wrong origin')
        state = read(target, [seed, 'broad', COUNT, origin], record0['seal'])['state']
        before = digest(state)
        tasks = list(TARGETS)
        Random(f'af/{seed}/order').shuffle(tasks)
        book = fresh(state)
        for pos, k in enumerate(tasks):
            acquire(t, book, k, pos)
        order = list(curriculum(seed))
        require(len(order) == TURNS[-1] and max(order) < 60, 'target exposure')
        seals, prev = [], 0
        for turn in TURNS:
            for j in range(prev, turn):
                step(t, book, order[j], j)
            require(sum(r[2] == 156 for r in book['log']) == 8+turn//6, 'block drift')
            body = encode(book)
            (target/f'turn{turn}.json').write_text(body)
            seals.append(digest(body))
            book = restore(target, turn, seals[-1])
            require(memory_kib() < 1048576, 'resource stop')
            prev = turn
        require(digest(state) == before and digest([t.base.state(), t.stock]) == record0['frozen'],
                'starting pupil changed')
    require(proof == record0['proof'], 'protection drift')
    (target/'turns.json').write_text(encode(seals))
    timing = dict(seconds=perf_counter()-start, peak=memory_kib())
    (target/'train.time').write_text(encode(timing))
    print('trained', seed, round(timing['seconds'], 2), flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        list(pool.map(partial(train, folder=Path(sys.argv[1])), FRESH))
