"""Fresh matched tests after removing the canonical-order bias in HY training."""
from pathlib import Path
import json
import sys

from vibeweights.specialists11gh import pin,wire

if __package__:
    from . import effort11hy as lab
else:
    import effort11hy as lab

TEST = range(25964,25996)
ROOT = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/effort11hy'


def teach(beta,router):
    records = [lab.training(seed,beta,router) for seed in lab.TRAIN]
    return records,lab.effort.fit(r for _,_,samples in records for r in samples)


def run():
    beta,router = lab.ht.lab.coefficients(),lab.hx.train()
    training,coef = teach(beta,router)
    old = (ROOT/'hy.json').read_bytes()
    legacy = tuple(map(tuple,json.loads(old)['coefficients']))
    records,checks = [],[]
    for family in lab.FAMILIES:
        jobs,expected = [],[]
        for seed in TEST:
            prep = lab.ht.prepare(seed,family)
            for world in lab.WORLDS:
                row,job,plans = lab.trial(seed,family,world,prep,beta,router,coef)
                end,_,lessons = lab.stream(seed,family,world,prep)
                states,actions = lab.learn(prep,lessons,beta)
                prior,log = lab.effort.apply(states,prep[0][3],legacy,'priority',2,
                                             lab.invoice(prep,beta,router),seed)
                old_head = lab.ht.lab.t.Head.build(prior)
                tasks = prep[0][-1]
                before = old_head.solve(tasks)
                if actions!=row[5]:
                    raise ArithmeticError('different paid stream')
                goals = [int(lab.dot(end[w],x)<0) for w,x in tasks]
                mask = lab.ht.bits(a==b for a,b in zip(before,goals,strict=True))
                charge = [sum(u*5**lab.W.index(w) for w,_,u,_ in log),sum(n for _,_,_,n in log)]
                row[6].append(charge)
                row[7].append(format(mask,'024x'))
                jobs.append((job[0]+lab.ht.gp.lab.job([old_head],tasks)[0],job[1]))
                expected.append(plans+[before])
                records.append(row)
        actual,mark = lab.ht.gp.lab.restart(jobs)
        if wire(expected)!=wire(actual) or pin(wire(expected))!=mark:
            raise ArithmeticError('different standalone inference')
        checks.append(mark)
    return dict(schema='vw-sample-1',published=0,base=pin(old),training=training,
                coefficients=coef,arms=(*lab.ARMS,'original'),limits=(*lab.LIMITS,2),rows=records,checks=checks)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
