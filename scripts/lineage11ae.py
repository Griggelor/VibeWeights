"""Independent parents and broad courses. No examination is run during preparation."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import sys
from time import perf_counter

from lineage11q import build as parent, sealed, digest, encode, require
from course11ad import train, prepare, build, materials, teach, block, packets, COUNT
from teaching11ad import Teacher, order
from train11ad import advance, save

FRESH = [*range(14521, 14537), *range(15521, 15537)]


def initial(seed, live):
    base = train(seed, prepare(seed, live.open.model), 'binary')[1]
    raw, _, packed, _ = build(seed, dict(materials(seed, base)), True)
    stock = json.loads(packed[0])[2]
    _, reader = teach(seed, raw, 'dream')
    t = Teacher(seed, base, stock)
    saved, origin = block(seed, dict(packets(seed, base, stock)), json.loads(reader[0])[1],
                          t.rules, 'active')[:2]
    _, state, log = json.loads(saved)
    births = [e['task'] for e in log if e['added']]
    require(len(births) == len(state['paths']) and state['last'] == 7, 'missing private path')
    return t, dict(state=state, origins=births, history=[]), origin


def prepare_line(seed, folder):
    start = perf_counter()
    require(seed in FRESH, 'unknown parent')
    target = folder/str(seed)
    target.mkdir(parents=True, exist_ok=True)
    row = parent(seed, folder, root_seed=seed-420)
    with sealed(seed, folder, row) as (live, _, _, _, proof):
        t, snap, origin = initial(seed, live)
        frozen = digest([t.base.state(), t.stock])
        tasks = list(order(seed, 'broad'))
        advance(t, snap, tasks, 0, COUNT)
        require(len(snap['history']) == COUNT and sum(bool(v[5]) for v in snap['history']) == 256
                and frozen == digest([t.base.state(), t.stock]), 'course drift')
        seal = save(target, [seed, 'broad', COUNT, origin], snap)
    record = dict(lineage=row, origin=origin, frozen=frozen, seal=seal, proof=proof)
    (target/'fresh.json').write_text(encode(record))
    print('prepared', seed, round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        list(pool.map(partial(prepare_line, folder=Path(sys.argv[1])), FRESH))
