"""Reconstruct both worlds without the learner, model runtime or teacher."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from random import Random

import verify_fr as fr
import verify_fy as fy

PIN = '6122abc0c9db63731f4801df5887124d012d61dba77f8bf00a972a4e19a9921b'
ARMS = ('gated','simple','predict','periods','list')


def require(ok):
    if not ok:
        raise ValueError('inconsistent GB comparison')


@lru_cache(maxsize=64)
def series(seed, reverse):
    kinds = fr.KINDS*4
    Random('FR-order-'+str(seed)).shuffle(kinds)
    switches = rare = 0
    for j,kind in enumerate(kinds):
        deadline = Random(f'FY-new-{seed}-{j}').randint(6,14)
        rng = Random(f'FR-world-{seed}-{j}')
        start, length = rng.randint(4,10), rng.randint(3,6)
        paths, hits = [(fr.history(seed),1.)], Counter()
        for t in range(20):
            frac = {'stable':0,'abrupt':t>=start,'gradual':max(0,min(1,(t-start+1)/length)),
                    'temporary':start<=t<start+length}[kind]
            block = [0]*8
            for _ in range(32):
                flip = rng.random()<frac
                rank = rng.choices(range(4),[1,2,5,10] if flip else [10,5,2,1])[0]
                slot = 2*rank + ((flip and reverse)!=(rng.random()>=.8))
                block[slot] += 1
                hits[slot,rng.randrange(20)] += 1
            if t < deadline:
                paths = fr.advance(paths,block)
        switches += paths[0][1]<.5
        rare += sum(n for n in hits.values() if n<=2)
    return switches,rare


def check(report):
    require(report['schema']=='vw-gb-1' and type(report['published']) is int and report['published']==0
            and report['fields']==fr.FIELDS and report['forecast']==fy.WEIGHTS)
    require(set(report['starts'])=={'reverse','retain'})
    bills, comparisons, totals = {},{},{}
    for view, rows in report['starts'].items():
        require(len(rows)==32)
        for seed,row in enumerate(rows,672):
            k,rare = series(seed,view=='reverse')
            require(row['seed']==seed and type(row['switches']) is int and row['switches']==k)
            ref = row['arms']['list']
            require(set(row['arms'])==set(ARMS) and ref[12]==0)
            for name,counts in row['arms'].items():
                require(all(type(x) is int and x>=0 for x in counts))
                r,w,o,lost,rr,rw,ro,cost,missing,own,teach,delay,changes,old,bad = counts
                require(r+w+o==10240 and rr+rw+ro==rare and rr<=r and rw<=w and ro<=o)
                require(lost<=old and old-lost<=r and r+w<=old+bad<=10240)
                require([cost,delay,old,bad]==[ref[7],ref[11],*ref[13:]])
                require(own+2*teach<=cost<=96 and missing+teach<=cost and delay*2<=cost)
                require(0<=changes<=min(delay,k if name in ('gated','simple') else 16))
            bill = ref[7:12]
            require(bills.setdefault(seed,bill)==bill)
        totals[view] = {a:list(map(sum,zip(*(r['arms'][a] for r in rows),strict=True))) for a in ARMS}
        diffs = {}
        for arm in ARMS[1:]:
            delta = [r['gated'][0]-r[arm][0]+4*(r[arm][1]-r['gated'][1])
                     for r in (item['arms'] for item in rows)]
            diffs[arm] = [sum(delta),sum(sorted(delta)[:-2]),sum(d>0 for d in delta),sum(d<0 for d in delta)]
        comparisons[view] = diffs
    require(fr.wire(comparisons)==fr.wire(report['comparisons']))
    passed = all(d>0 and trim>0 and w>l for peers in comparisons.values() for d,trim,w,l in peers.values())
    require(report['passed'] is passed)
    return totals


if __name__=='__main__':
    data = fr.bound(Path(__file__).with_name('retarget11gb.json').read_bytes(),PIN)
    totals = check(data)
    probes = [(('published',),False),(('passed',),True),(('forecast',),'unknown'),
              (('fields',0),'wrong'),(('comparisons','retain','list',0),0)]
    for view in ('reverse','retain'):
        root = ('starts',view,0)
        probes.extend([(root+('switches',),-1),(root+('seed',),0)])
        for i,n in [(0,0),(3,99999),(6,0),(7,0),(11,False),(12,17),(14,0)]:
            probes.append((root+('arms','gated',i),n))
    print(fr.wire(dict(totals=totals,mutations=fr.mutations(check,data,probes))).decode())
