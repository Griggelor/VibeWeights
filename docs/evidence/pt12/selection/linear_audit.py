"""Exploratory specificity check against a narrow linear prior on whole B lessons."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'guard'))
import transfer as t
from vibeweights import practice12 as p, guard12 as g, reason12 as r


def narrow(rows,seed,check,prior):
    # Same digit-weight range as the expression family with a small extra coefficient.
    def predict(w,a,b):
        return r.predict(dict(linear=[0,*w,1]),a,b)
    pairs = p.probes(seed)
    candidates = [(x,y) for x in range(5) for y in range(5)]
    candidates.sort(key=lambda w: (sum(v!=0 for v in w),sum(w),w))
    if prior:
        candidates.sort(key=lambda w:-sum(predict(w,a,b)==v for a,b,v in rows))
    count = 0
    while len(candidates)>1 and count<8:
        leader = candidates[0]
        def size(q):
            y = predict(leader,*q)
            return sum(predict(w,*q)==y for w in candidates)
        q = min(pairs[:4],key=size)
        pairs.remove(q)
        y = predict(leader,*q)
        ok = check(*q,y)
        count += 1
        candidates = [w for w in candidates if (predict(w,*q)==y)==ok]
    if len(candidates)!=1:
        return None,count,0
    model = dict(linear=[0,*candidates[0],1])
    status,checks = g.screen(model,r.predict,check,seed=seed,used=[(a,b) for a,b,_ in rows])
    return model if status=='accepted' else None,count,len(checks)


def run(seeds):
    report = Counter()
    questions = list(t.fresh.new_pairs())
    def check(a,b,y):
        return str(3*int(a)+int(b))==y
    for host in t.e.HOSTS:
        all_rows = [(*q,y) for q,y,_ in t.e.read(host)['B']['whole']]
        for seed in seeds:
            rows = Random(seed).sample(all_rows,96)[:8]
            hits = sum(check(*item) for item in rows)
            report['panels']+=1
            report['at least one correct']+=bool(hits)
            for arm in ['focused','narrow','narrow_blind']:
                if arm=='focused':
                    trial = g.compose(rows,check,review=check,seed=seed,focused=True)
                    model,n,k = trial['cell'],len(trial['trace']),len(trial['checks'])
                    predict = t.c.predict
                else:
                    model,n,k = narrow(rows,seed,check,arm=='narrow')
                    predict = r.predict
                success = model is not None and all(check(a,b,predict(model,a,b)) for a,b in questions)
                report[arm+' full']+=success
                report[arm+' full without a hit']+=success and hits==0
                report[arm+' full with a hit']+=success and hits>0
                report[arm+' incorrect']+=model is not None and not success
                report[arm+' questions']+=n
                report[arm+' checks']+=k
    print(seeds,json.dumps(report,sort_keys=True))


if __name__=='__main__':
    run(range(12060,12065))
    run(range(12070,12102))
