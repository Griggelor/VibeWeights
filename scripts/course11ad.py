"""Reconstruct the PT11AC checkpoint and continue on the original input interface."""
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from lineage11ac import DATA, SEEDS, digest, encode, require, protected, memory_kib
from trial_joint11ab import (train, prepare, materials, build, teach, initial, predict, sample,
                             FORMS, VERBS, targets)
from trial_learning11ac import packets, block, schedule, answer
from vibeweights.learning11ac import lesson
from vibeweights.lesson11ab import tokens

COUNT = 1536
STEP = 96


def rebuild_ac(seed, live):
    base = train(seed, prepare(seed, live.open.model), 'binary')[1]
    raw, _, packed, _ = build(seed, dict(materials(seed, base)), True)
    paths = json.loads(packed[0])[2]
    summary, reader = teach(seed, raw, 'dream')
    rules = [v for v in paths if v['kind'] in ('patch','feature')]
    saved = block(seed, dict(packets(seed, base, paths)), json.loads(reader[0])[1], rules, 'active')
    evidence = json.loads((DATA/'learning11ac.json').read_text())['rows'][SEEDS.index(seed)]
    require(evidence['seed'] == seed and evidence['weights'] == packed[1] and evidence['reader'] == summary['reader']
            and evidence['arms']['active']['seal'] == saved[1], 'PT11AC drift')
    _, state, log = json.loads(saved[0])
    origins = [e['task'] for e in log if e['added']]
    require(len(origins) == len(state['paths']) and state['last'] == 7, 'missing private path')
    return base, paths, state, origins, saved[1]


def restore(seed, folder):
    with protected(seed, folder) as (live, _, _, _, proof):
        base, stock, state, origins, seal = rebuild_ac(seed, live)
        print(seed, seal[:10], len(origins), flush=True)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial
    import sys
    with ProcessPoolExecutor(7) as pool:
        list(pool.map(partial(restore, folder=Path(sys.argv[1])), SEEDS))

