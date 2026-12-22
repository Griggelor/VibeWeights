"""Trusted host context for experiments on all 32 PT11O private continuations."""
from contextlib import contextmanager
import json
from pathlib import Path

from trial_transfer11o import Course, lineage, preserve, verify_old, items, retention, require, digest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'docs/evidence/pt11'
GROUPS = (range(1901, 1917), range(1921, 1937))
SEEDS = [s for group in GROUPS for s in group]


@contextmanager
def protected(seed, folder, parents=None, records=None):
    row = json.loads((DATA/'transfer11o.json').read_text(encoding='utf-8'))['rows'][SEEDS.index(seed)]
    require(row['seed'] == seed-100, 'course lineage')
    previous = 1701+(seed-1901) % 20
    base, ancestor, active, end = lineage(previous, parents, records)
    normal = (folder/f'{seed-100}-3-normal.json').read_text(encoding='utf-8')
    final = row['phases'][-1]
    sealed = normal, final['receipt']
    live = Course.restore(ancestor, active, row['stream'], *sealed)
    require(active.save()[1] == row['parent'] and end['receipt'] == live.origin, 'changed parent')
    start = ancestor.save(), active.save(), digest(base)
    before = preserve(base, previous-60)
    past = [r for f in range(4) for r in items(previous, f, 'exam', 64)]
    old = retention(live.pupil, past)
    require(all(sum(values) == final['past'][k]['joint'] for k, values in old.items()),
            'wrong private starting performance')
    proof = dict(parent=sealed[1], private=digest(old), joint=sum(old['combined']),
                 neural=sum(old['neural']), core=digest(before))
    yield live, active, previous, proof
    require((ancestor.save(), active.save(), digest(base)) == start and live.save() == sealed,
            'changed earlier course')
    require(old == retention(live.pupil, past), 'private performance changed')
    require(verify_old(ancestor, base, previous-60, before) == 1024, 'core changed')
    proof.update(private_checked=256, core_checked=1024)


def compare(rows, delta):
    results = []
    for group in GROUPS:
        ds = [delta(r) for r in rows if r['seed'] in group]
        require(len(ds) == 16, 'missing courses')
        wins = sum(d > 0 for d in ds)
        results.append(dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9))
    return results


def rebuild(seed, folder, parents, records):
    from tasks11o import training
    previous = 1701+(seed-1901) % 20
    base, ancestor, active, end = lineage(previous, parents, records)
    row = json.loads((DATA/'transfer11o.json').read_text(encoding='utf-8'))['rows'][SEEDS.index(seed)]
    course = Course(active, row['stream'])
    for step, phase in enumerate(training(seed-100, active.meanings)):
        course.advance(phase)
        saved = course.save()
        require(saved[1] == row['phases'][step]['receipt'], 'PT11O mismatch')
        course = Course.restore(ancestor, active, row['stream'], *saved)
    (folder/f'{seed-100}-3-normal.json').write_text(saved[0], encoding='utf-8')


if __name__ == '__main__':
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=False)
    job = partial(rebuild, folder=args.folder, parents=args.parents, records=args.records)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(job, SEEDS))
