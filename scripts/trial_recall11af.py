"""Evaluate the sealed PT11AF course without affecting subsequent lessons."""
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys
from time import perf_counter

from teach11af import (FRESH, TURNS, COUNT, TARGETS, read, initial, fresh, step, acquire, sealed,
                       restore, curriculum, digest, encode, require, memory_kib)
from exam11af import panel, measure
from retention11ae import audit


def verify(t, state, first, resumed, order):
    """Check the target boundary, resume, and remove one acquisition plus its evidence."""
    clean = fresh(state)
    tasks = [e[1] for e in first['log']]
    require(sorted(tasks) == list(TARGETS), 'wrong acquisition sequence')
    for pos, k in enumerate(tasks[:-1]):
        acquire(t, clean, k, pos)
    rewind = encode(clean)
    acquire(t, clean, tasks[-1], 7)
    require(first == clean, 'target restart drift')
    for j in range(96):
        step(t, clean, order[j], j)
    require(clean == resumed, 'uninterrupted execution drift')
    removed = json.loads(rewind)
    reference = fresh(state)
    for pos, k in enumerate(tasks):
        if pos != 7:
            acquire(t, reference, k, pos)
    for j in range(6):
        step(t, removed, order[j], j)
        step(t, reference, order[j], j)
    require(removed == reference and first['log'][-1][-1] not in {r[-1] for r in removed['log']}
            and removed['full'] != first['full'], 'withdrawal drift')
    return dict(removed=tasks[-1], clean=digest(removed), restart=True)


def run(seed, folder):
    start = perf_counter()
    target = folder/str(seed)
    record = json.loads((target/'fresh.json').read_text())
    row = record['lineage']
    seals = json.loads((target/'turns.json').read_text())
    require(seed in FRESH and row['m'] == seed-420 and len(seals) == len(TURNS), 'wrong course')
    with sealed(seed, folder, row) as (live, _, _, _, proof):
        t, _, origin = initial(seed, live)
        require(origin == record['origin'], 'wrong learner')
        source = read(target, [seed, 'broad', COUNT, origin], record['seal'])
        frozen = digest(source)
        before = source['state']
        panels, anchors = panel(t), {}
        curve = [measure(t, fresh(before), -1, panels, anchors)]
        order = list(curriculum(seed))
        history = []
        safety = {}
        for turn, seal in zip(TURNS, seals):
            book = restore(target, turn, seal)
            log = book['log']
            require(len(log) == 8+turn and log[:len(history)] == history
                    and [r[1] for r in log[8:]] == order[:turn]
                    and sum(r[2] for r in log) == 8*156+28*turn+128*(turn//6), 'course mismatch')
            history = log
            if turn == 0:
                first = book
            if turn == 96:
                proof2 = verify(t, before, first, book, order)
            if turn in (96, TURNS[-1]):
                checks = audit(t, before, book['state'], source['origins'])
                for g in ('rare', 'dependent'):
                    require(checks[g]['missing'] == checks[g]['changed'] == 0, 'old outputs changed')
                safety[str(turn)] = {g:checks[g] for g in ('rare', 'dependent')}
            curve.append(measure(t, book, turn, panels, anchors))
            require(digest(encode(book)) == seal, 'measurement feedback')
        require(frozen == digest(source) and record['frozen'] == digest([t.base.state(), t.stock]),
                'changed source')
    require(record['proof'] == proof, 'protection drift')
    return dict(seed=seed, **record, seals=seals, curve=curve, safety=safety, replay=proof2,
                answers=sum(r[2] for r in history), log=digest(history),
                private_bytes=len(encode(book['full']).encode())), dict(
                    seconds=perf_counter()-start, peak=memory_kib())


def write(seed, folder, out):
    row, times = run(seed, folder)
    (out/f'{seed}.json').write_text(encode(row))
    (out/f'{seed}.time').write_text(encode(times))
    print('evaluated', seed, round(times['seconds'], 2), flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        list(pool.map(partial(write, folder=Path(sys.argv[1]), out=Path(sys.argv[2])), FRESH))
