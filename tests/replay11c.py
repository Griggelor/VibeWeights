"""Optional independent scalar replay over retained PT11C journals.

Use normal Python. These assertions are intentional cross-checks, not an
ingestion path for untrusted journals. The PT11A checkpoints must exist before running this check.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sqlite3

from test_projection_audit11c import infer, scalar_fit, unit, dot, fit
from test_audit11c import readout, flatten, replay
from trial_rates07 import forward

ROOT = Path(__file__).resolve().parents[1]/"docs/evidence/pt11"


def rng(*keys):
    s=':'.join(map(str,keys))
    return random.Random(int(sha256(s.encode()).hexdigest(),16))


def x(r):
    return tuple(r.uniform(-1,1) for _ in range(3))+(1.,)


def classify(core,head,panel):
    return [(readout(core,head,v)[1]>=.5)==y for v,y in panel]


def totals(before,after):
    b={i for i,f in enumerate(before) if f}
    c={i for i,f in enumerate(after) if f}
    return [len(c),len(b-c),len(c-b)]


def old(seed,subject,split,size):
    r=rng('data',subject,split,seed)
    by_label=[[],[]]
    while min(map(len,by_label))<size//2:
        v=x(r)
        s,t,u,_=v
        y=int({'old_a':20*s+12*t-7*u+2,'old_b':-4*s+10*t+6*u-1,
               'new':-20*s+8*t+16*u-1,'omitted':10*s-16*t+20*u+1}[subject]>0)
        if len(by_label[y])<size//2: by_label[y].append((v,bool(y)))
    result=by_label[0]+by_label[1]
    r.shuffle(result)
    return result


def later(base,seed,blocked):
    core=base['shared']
    heads=base['heads'].copy()
    for n in range(96):
        s=('old_a','old_b')[n%2]
        head=heads[s]
        for x,y in old(seed,s,f'pt11c5-old-{n}',8):
            assert x not in blocked
            blocked.add(x)
            h,p=readout(core,head,x)
            d=.08*(y-p)
            g=[.1*d*w*(1-t)*(1+t) for w,t in zip(head[:4],h[:4])]
            core=[[w+a*v for w,v in zip(row,x)] for row,a in zip(core,g)]
            head=[w+d*t for w,t in zip(head,h)]
        heads[s]=head
    return dict(shared=core,heads=heads)

def original(folder):
    a=json.loads((ROOT/"pt11c.json").read_text(encoding="utf-8"))
    assert a["seeds"]==list(range(401,417))
    maxerr=Counter()
    count=Counter()
    for j,seed in enumerate(a['seeds']):
        course=json.loads((folder/f'pt11c-{seed}.json').read_text(encoding='utf-8'))
        assert course['seed']==seed
        models=course['models']
        start=models['before'][0]
        assert models['before'][1]==start
        r=rng('pt11c-v1','teach',seed)
        pools=[[x(r) for _ in range(32)] for _ in range(24)]
        r=rng('pt11c-v1','switch-exam','same',seed)
        switch=[x(r) for _ in range(512)]
        assert len(set(switch).union(*map(set,pools)))==512+768
        data={'switch':[(v, 5*v[0]-7*v[1]+3*v[2]>0) for v in switch]}
        for name in a['subjects'][1:]:
            data[name]=old(seed,name,'pt11c-v1-exam-same',256)
        before={s:classify(start['shared'],start['heads'][s],data[s]) for s in a['subjects']}
        assert [[sum(b),0,0] for b in before.values()]==a['scores']['before'][j]
        for mode in ('random','uncertain','diverse'):
            for rate in (1.,.1,.01,0.):
                key=f'{mode}_{rate:g}'
                target,checksum=replay(start,pools,rate,mode)
                log=course['logs'][key]
                assert checksum==log['selections'],(seed,key)
                count['runs']+=1
                count['rounds']+=24
                for n,(core,head) in target.items():
                    tag=f'{key}@{n}'
                    model=models[tag][0]
                    assert model==models[tag][1]
                    for s in a['subjects'][1:]:
                        assert start['heads'][s]==model['heads'][s]
                    assert (start['shared']==model['shared'])==(rate==0.)
                    for part,v,w,base in [('shared',flatten(core),flatten(model['shared']),flatten(start['shared'])),('switch',head,model['heads']['switch'],start['heads']['switch'])]:
                        maxerr[part+'_L2']=max(maxerr[part+'_L2'],math.dist(v,w))
                        maxerr[part+'_max']=max(maxerr[part+'_max'], max(abs(x-y) for x,y in zip(v,w)))
                        drift=math.dist(base,v)
                        maxerr['drift']=max(maxerr['drift'],abs(drift-log['drift'][str(n)][part]))
                        if n==24: assert round(drift,8)==a['drift'][key][j][int(part=='switch')]
                        count['bitwise_different']+=sum(x!=y for x,y in zip(v,w))
                        count['active_parameters']+=len(v)
                    count['states']+=1
                    for index,s in enumerate(a['subjects']):
                        after=classify(core,head if not index else start['heads'][s],data[s])
                        if not index:
                            stored=[(forward(model,s,v)[1]>=.5)==y for v,y in data[s]]
                            assert stored==after, (seed,tag)
                            count['individual_switch_crosscheck']+=len(after)
                        expected=totals(before[s],after)
                        assert expected==a['scores'][tag][j][index], (seed,tag,s,expected,a['scores'][tag][j][index])
                        count['old' if index else 'switch']+=len(data[s])
                        count['score_triples']+=1
    print('count',count,'maxerr',maxerr)

    assert max(maxerr["shared_L2"],maxerr["switch_L2"]) < 1.e-11


def projected(folder):
    a=json.loads((ROOT/"projected11c.json").read_text(encoding="utf-8"))
    assert [r["seed"] for r in a["rows"]] == list(range(601,617))
    maxerr=Counter()
    count=Counter()
    for row in a['rows']:
        seed=row['seed']
        source=folder/f"pt11a-v1-{seed}-spaced.db"
        db=sqlite3.connect(source.resolve().as_uri()+"?mode=ro",uri=True)
        try:
            start=json.loads(db.execute("SELECT model FROM lessons10 WHERE n=96").fetchone()[0])
        finally:
            db.close()
        r=rng('pt11c-v1','teach',seed)
        pools=[[x(r) for _ in range(32)] for _ in range(24)]
        blocked=set()
        for pool in pools:
            assert len(set(pool))==32 and blocked.isdisjoint(pool)
            blocked.update(pool)
        full,receipt=replay(start,pools,1.,'uncertain')
        assert receipt==row['selections']['full']
        fc,fh=full[24]
        fd=[dot(unit(fh[:4]),[x-y for x,y in zip(c,s)]) for c,s in zip(zip(*fc),zip(*start['shared']))]
        weights={'post':(fh,fd)}
        for arm,mode in [('online','uncertain'),('random','random')]:
            h,d,key=scalar_fit(start,seed,mode)
            assert key==row['selections'][arm]
            weights[arm]=(h,d)
            payload,check=fit(start,seed,mode)
            assert key==check
            actual=sum(json.loads(payload),[])
            maxerr[arm]=max(maxerr[arm],max(abs(p-q) for p,q in zip(h+d,actual)))
        subsequent=later(start,seed,blocked)
        for phase,base in [('after',start),('fresh',subsequent)]:
            r=rng('pt11c-v1','switch-exam',phase,seed)
            switch=[x(r) for _ in range(512)]
            assert len(set(switch))==512 and blocked.isdisjoint(switch)
            blocked.update(switch)
            data={'switch':[(v, 5*v[0]-7*v[1]+3*v[2]>0) for v in switch]}
            for name in a['subjects'][1:]:
                data[name]=old(seed,name,'pt11c-v1-exam-'+phase,256)
            before={s:classify(start['shared'],start['heads'][s],data[s]) for s in a['subjects']}
            target=row['scores'][phase]
            assert [sum(b) for b in before.values()]==target['before']
            for index,s in enumerate(a['subjects'][1:]):
                after=classify(base['shared'],base['heads'][s],data[s])
                assert totals(before[s],after)==target['old'][index]
            for arm in ['online','post','full','random']:
                if arm=='full':
                    decisions=classify(fc,fh,data['switch'])
                else:
                    h,d=weights[arm]
                    decisions=[(infer(base['shared'],h,d,v)[1]>=.5)==y for v,y in data['switch']]
                assert totals(before['switch'],decisions)==target[arm],(arm,seed,phase,totals(before['switch'],decisions),target[arm])
                count[arm+'_'+phase]+=sum(decisions)
    print('count',count,'maxerr',maxerr)

    assert max(maxerr.values()) < 1.e-11


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable audit assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--original",type=Path)
    parser.add_argument("--projected",type=Path)
    args=parser.parse_args()
    if args.original is None and args.projected is None:
        parser.error("Provide at least one journal directory")
    if args.original:
        original(args.original)
    if args.projected:
        projected(args.projected)
