"""Reconstruct the archived and genuinely fresh PT11Q lines from scratch."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from functools import partial
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from trial_development11m import freeze, study, materials as lessons_m
from trial_curriculum11n import (VERSION, Pupil, advance, evidence_error, grounding,
                                 materials as lessons_n, preserve, verify_old, items)
from trial_transfer11o import Course, retention, training, require, digest, encode
from trial_inquiry11p import Law, materials, Worlds, run_arm
from vibeweights.development11m import Course as Deep

DATA = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
GROUPS = (range(2501, 2517), range(2521, 2537))
SEEDS = [s for group in GROUPS for s in group]


def build(seed, folder, *, root_seed=None):
    if root_seed is None:
        require(seed in SEEDS, 'unknown historical line')
        m = (1641 if seed in GROUPS[0] else 2201) + (seed-2501) % 20
    else:
        require(seed not in SEEDS, 'cannot override a historical line')
        m = root_seed
    n, o, p = m+60, m+160, m+260
    with TemporaryDirectory() as root:
        base = freeze(Path(root), m)[0]['spaced96']
    ancestor, _ = study(base, f'balanced/{m}', 'deep', lessons_m(m))
    plan = lessons_n(n)[0]['linked']
    groups = [plan[i:i+25] for i in range(0, 100, 25)]
    nid = digest([VERSION, n, 'active', ancestor.receipt, groups])
    active = Pupil(ancestor, nid, 'active', grounding(n))
    for group in groups:
        advance(active, group, evidence_error(group, active.meanings))
        active = Pupil.restore(ancestor, nid, 'active', *active.save())
    lessons = training(o, active.meanings)
    oid = digest(['pt11o-v1', o, active.save()[1], lessons])
    live = Course(active, oid)
    for phase in lessons:
        live.advance(phase)
        live = Course.restore(ancestor, active, oid, *live.save())
    law = Law('plus')
    raw, offers = materials(p)
    examples = [(ep, law(ep)) for ep in raw]
    worlds = Worlds(live.open.model, examples)
    pid = digest(['pt11p', live.save()[1], p, 'invent', examples, offers])
    record, journal, pick = run_arm(worlds, pid, examples, p, 'invent', offers, law)
    choice = worlds.keys[pick]
    spec = worlds.specs[choice[0]-1] if choice[0] else None
    if seed in GROUPS[0]:
        prior = json.loads((DATA/'inquiry11p.json').read_text(encoding='utf-8'))['rows'][p-1901]
        arm = prior['worlds']['plus']['arms']['invent']
        require(prior['seed'] == p and prior['proof']['parent'] == live.save()[1]
                and arm['receipt'] == record['receipt'] and list(choice) == arm['choice'],
                'historical drift')
    data = [base, ancestor.save(), active.save(), live.save(), journal.save(), spec]
    (folder/f'{seed}.json').write_text(encode(data), encoding='utf-8')
    return dict(seed=seed, m=m, base=digest(base), deep=ancestor.receipt, nid=nid,
                oid=oid, parent=live.save()[1], journal=record['receipt'],
                choice=choice, spec=spec, seal=digest(data))


@contextmanager
def protected(seed, folder):
    row = json.loads((DATA/'lineage11q.json').read_text(encoding='utf-8'))[SEEDS.index(seed)]
    with sealed(seed, folder, row) as result:
        yield result


@contextmanager
def sealed(seed, folder, row):
    data = json.loads((folder/f'{seed}.json').read_text(encoding='utf-8'))
    require(row['seed'] == seed and digest(data) == row['seal'], 'untrusted lineage')
    base, saved, a, l, journal, spec = data
    m = row['m']
    ancestor = Deep.restore(base, f'balanced/{m}', 'deep', saved, row['deep'])
    active = Pupil.restore(ancestor, row['nid'], 'active', *a)
    live = Course.restore(ancestor, active, row['oid'], *l)
    before = preserve(base, m)
    past = [r for f in range(4) for r in items(m+60, f, 'exam', 64)]
    old = retention(live.pupil, past)
    proof = dict(parent=l[1], core=digest(before), private=digest(old))
    yield live, spec, past, old, proof
    after = [base, ancestor.save(), active.save(), live.save(), journal, spec]
    require(digest(after) == row['seal'] and live.save()[1] == row['parent'], 'parent changed')
    require(old == retention(live.pupil, past), 'private performance changed')
    require(verify_old(ancestor, base, m, before) == 1024, 'core changed')
    proof.update(private_checked=256, core_checked=1024)


def compare(rows, delta):
    results = []
    for group in GROUPS:
        ds = [delta(r) for r in rows if r['seed'] in group]
        require(len(ds) == 16, 'missing courses')
        wins = sum(d > 0 for d in ds)
        results.append(dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(partial(build, folder=args.folder), SEEDS))
    for field in ('base', 'deep', 'parent', 'journal', 'seal'):
        require(len({r[field] for r in rows}) == len(SEEDS), 'duplicate parent')
    print(encode(rows))
