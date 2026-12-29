"""Refit the correction exactly and audit allocation outcomes using only Python."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).parent
PINS = ['a336264376e3d3b938c236c29f15040e325ff94c06be310135af7bb926aa00f8',
        'c9e6a558500cebfcbc5e4be0072765522c9240adfbf1604bce04d6f48f4c4459']
BASE = 'learned fixed fresh middle stop flex forecast myopic fk_fy'.split()
SIZES = (1,1,2,4,8)


def check(ok):
    if not ok:
        raise ValueError('inconsistent GQ evidence')


def charges(row,early,cap,size):
    check(all(type(n) is int and n>=0 for n in row))
    check(sum(row[:3])==640*size and row[13]>=row[3] and sum(row[13:15])<=640*size)
    check(row[11]<=cap and row[7]==early+row[11] and row[12]<=size)
    check(row[7]>=max(row[8]+row[10],row[9]+row[10]*2))
    check(all(a>=b for a,b in zip(row[:3],row[4:7],strict=True)))


def recover(log):
    x,y,draws = [],[],Counter()
    for seed,(s,groups) in zip(range(880,928),log,strict=True):
        check(s==seed)
        for j,(n,(early,cap,arm,stats,samples)) in enumerate(zip(SIZES,groups,strict=True)):
            check(arm==Random(f'GQ-route-{s}-{j}').randrange(4) and len(stats)==15)
            check(stats[11]==(0 if arm==3 else cap))
            charges(stats,early,cap,n)
            draws[arm] += 1
            for v,t in samples:
                check(len(v)==12 and v[0]==100 and all(type(a) is int for a in v+[t]))
                x.append(v)
                y.append(100*t)
    # Integer Gram matrix, with the denominator of each feature restored.
    cols = list(zip(*x,strict=True))
    normal = []
    for i,c in enumerate(cols):
        row = [sum(a*b for a,b in zip(c,t,strict=True)) for t in cols+[y]]
        row[i] += 32*100**2
        normal.append(list(map(Fraction,row)))
    for i in range(len(cols)):
        pivot = [x/normal[i][i] for x in normal[i]]
        for k,r in enumerate(normal):
            if k!=i:
                normal[k] = [a-b*r[i] for a,b in zip(r,pivot,strict=True)]
        normal[i] = pivot
    print('GQ training',len(y),sorted(draws.items()))
    return [round(r[-1]) for r in normal]


def score(r,price=4):
    return r[0]-price*r[1]-r[7]


def verify(data,weights,repeat):
    arms = BASE+(['same_before','same_after'] if repeat else [])
    check(data['published']==0 and data['arms']==arms and data['weights']==weights)
    check(data['schema']==('vw-change-repeat-1' if repeat else 'vw-change-1'))
    starts = range(960,1000) if repeat else range(928,960)
    if repeat:
        check(data['source']==PINS[0])
    results = {a:[] for a in arms[1:]}
    for seed,(s,groups) in zip(starts,data['rows'],strict=True):
        check(seed==s)
        for n,(early,cap,rows) in zip(SIZES,groups,strict=True):
            for a,r in zip(arms,rows,strict=True):
                check(len(r)==16 and r[13:15]==rows[0][13:15])
                charges(r,early,cap,n)
                check(sum(r[4:7])==sum(rows[0][4:7]))
                if a in ('fixed','fresh','middle','myopic','fk_fy'):
                    check(r[11]==cap)
                if a.startswith('same_'):
                    check(r[11]==rows[0][11])
            check(rows[1][15]==0 and rows[4][11]==0)
        for i,a in enumerate(arms[1:],1):
            results[a].append(sum(score(g[2][0])-score(g[2][i]) for g in groups))
    diffs = {a:[sum(v),sum(sorted(v)[:-2]),sum(z>0 for z in v),sum(z<0 for z in v)]
             for a,v in results.items()}
    passed = all(d>0 and trim>0 and w>l for d,trim,w,l in diffs.values())
    check(data['comparison']==dict(passed=passed,results=diffs))
    for i,a in enumerate(arms):
        records = [g[2][i] for _,groups in data['rows'] for g in groups]
        stats = list(map(sum,zip(*records,strict=True)))
        sizes = [sum(score(rows[0])-score(rows[i]) for _,groups in data['rows']
                     for n,(_,_,rows) in zip(SIZES,groups,strict=True) if n==k) for k in (1,2,4,8)]
        print(a,stats,[score(stats,p) for p in (2,4,8)],sizes)
    print('GQ',starts,'OK')


if __name__=='__main__':
    for i,file in enumerate(('value11gq','repeat11gq')):
        raw = (HERE/(file+'.json')).read_bytes()
        check(sha256(raw).hexdigest()==PINS[i])
        data = json.loads(raw)
        if i==0:
            weights = recover(data['lessons'])
        verify(data,weights,i==1)
