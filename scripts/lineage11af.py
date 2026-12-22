"""Build the same 1,536-lesson starting curriculum on independent PT11AF roots."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import sys
from time import perf_counter

from lineage11ae import parent, sealed, digest, encode, require, initial, COUNT, advance, order, save

FRESH = [*range(16521, 16537), *range(17521, 17537)]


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
