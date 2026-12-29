"""Fresh GM transfer test against the unchanged six frozen alternatives."""
from random import Random
import sys
import fused11gm as lab

STARTS = range(22128,22384)


def run():
    jobs,expected,items,removals,withdrawn,keys = [],[],[],[],[],[]
    for seed in STARTS:
        for world in lab.WORLDS:
            stages,rows,tasks,after,indices = lab.prepare(seed,world)
            for stage,row in zip(stages,rows,strict=True):
                jobs.append(lab.job(stage,tasks))
                expected.append([h.solve(tasks) for h in stage])
                items.append(row)
            removals.append(lab.job(after,tasks))
            withdrawn.append([h.solve(tasks) for h in after])
            keys.append(indices)
    plans,trace = lab.restart(jobs)
    alone,isolated = lab.restart([([heads[-1]],tasks) for heads,tasks in jobs])
    post,undo = lab.restart(removals)
    for result,reference in [(plans,expected),(alone,[r[-1:] for r in expected]),(post,withdrawn)]:
        if lab.wire(result)!=lab.wire(reference):
            raise ValueError('inconsistent independent application')
    for row,(_,tasks),plan in zip(items,jobs,plans,strict=True):
        truth = {w:lab.gh.target(row[0],w) for w in lab.WORDS}
        correct = [int(lab.dot(truth[w],x)<0) for w,x in tasks]
        row.extend(lab.evaluate(correct,plan))
    intervals = {}
    for w in lab.WORLDS:
        for stage in (1,2):
            trials = [r[5] for r in items if r[1:3]==[w,stage]]
            deltas = [int(t[-1],16).bit_count()-int(t[3],16).bit_count() for t in trials]
            rng = Random('GM-replication')
            values = sorted(sum(rng.choices(deltas,k=len(deltas))) for _ in range(9999))
            intervals[f'{w}-{stage}'] = [sum(deltas),values[249],values[9749],len(deltas)]
    return dict(schema='vw-gm-repeat-1',arms=lab.ARMS,rows=items,replay=trace,isolated=isolated,
                withdrawal=undo,nested=keys,summary=lab.summary(items),intervals=intervals)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(lab.wire(run()).decode())
