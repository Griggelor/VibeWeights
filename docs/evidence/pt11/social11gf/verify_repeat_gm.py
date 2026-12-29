"""Recompute the GM confirmation without project imports. Resample whole starts."""
from pathlib import Path
from random import Random
import runpy

gm = runpy.run_path(str(Path(__file__).with_name('verify_gm.py')))
wire = gm['wire']
digest = gm['digest']
ARMS = gm['ARMS']


def reconstruct():
    rows, plans, post, keys, summary, ci = [], [], [], [], {}, {}
    for seed in range(22128,22384):
        for world in ('aligned','shift'):
            records, answers, removal, key = gm['simulate'](seed,world)
            rows.extend(records)
            plans.extend(answers)
            post.append(removal)
            keys.append(key)
    rng = Random('GM-replication')
    resampling = [bytes(int(rng.random()*256) for _ in range(256)) for _ in range(9999)]
    for world in ('aligned','shift'):
        for stage in (1,2):
            trials = [r for r in rows if r[1:3]==[world,stage]]
            singles = [sum(int(v,16).bit_count() for v in column) for column in zip(*(r[4] for r in trials))]
            triples = [[int(v,16).bit_count() for v in column] for column in zip(*(r[5] for r in trials))]
            points = [x-y for x,y in zip(triples[-1],triples[ARMS.index('uniform')],strict=True)]
            values = sorted(sum(map(points.__getitem__,indices)) for indices in resampling)
            ci[f'{world}-{stage}'] = [sum(points),values[249],values[9749],256]
        diffs = {a: gm['gh']['diff']([x-y for x,y in zip(triples[-1],base,strict=True)])
                 for a,base in zip(ARMS[:-1],triples[:-1],strict=True)}
        passed = singles[-1]>=singles[0] and all(min(d,w-l)>0 for d,w,l,*_ in diffs.values())
        summary[world] = dict(diffs=diffs,singles=singles,triples=list(map(sum,triples)),passed=passed)
    return dict(schema='vw-gm-repeat-1',arms=ARMS,rows=rows,nested=keys,summary=summary,
                replay=digest(wire(plans)),isolated=digest(wire([v[-1:] for v in plans])),
                withdrawal=digest(wire(post)),intervals=ci)


if __name__=='__main__':
    raw = Path(__file__).with_name('repeat11gm.json').read_bytes()
    if raw!=wire(reconstruct())+b'\n':
        raise ValueError('inconsistent fresh GM measurement')
    print('GM confirmation OK')
