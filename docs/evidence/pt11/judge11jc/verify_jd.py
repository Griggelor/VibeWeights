"""Reconstruct local participation with primal image fits and exact conflict counts."""
from hashlib import sha256
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy
import sys

HERE = Path(__file__).resolve().parent
c = runpy.run_path(str(HERE/'verify_jc.py'))
v = c['v']
ref = v['ref']
pairs, normal, rnd, wire, digest, ridge = (c[k] for k in ('pairs','normal','rnd','wire','digest','ridge'))
rate, sign, cos, avg = (ref[k] for k in ('rate','sign','cos','avg'))
GRID = list(range(0,1001,250))
ARMS = 'acquired external quarter half three_quarters own validation ja'.split()
NAMES = 'clean reversed foreign both copy one absent'.split()
FROZEN = '165e59777d51d885a35e53151b6a2971df272058bc5cc48826bb3033a67fa910'


def material(x,y,seed):
    bins = [[] for _ in range(10)]
    for i,k in enumerate(y):
        bins[k].append(i)
    offset = 1000 if len(y)>1100 else 0
    slots = [Random(f'jd-{seed}-{k}').sample(pool[offset:],93) for k,pool in enumerate(bins)]
    if len({x[i].tobytes() for slot in slots for i in slot}) != 930:
        raise ValueError('reused data')
    origins, sources, lessons = [],[],[]
    for a,b in pairs:
        origin = x[slots[a][64:67]+slots[b][64:67]].sum(axis=0)
        origins.append(origin)
        def take(i,n):
            return tuple((tuple((6*x[j]-origin).tolist()),s) for block,s in ((slots[a],1),(slots[b],-1))
                         for j in block[i:i+n])
        sources.append((ridge(take(0,32)),ridge(take(32,32))))
        lessons.append([(take(64,n-2),take(62+n,2),take(85,8)) for n in [5,21]])
    return slots,origins,sources,lessons


def choices(seed,j,sources):
    k = Random(f'jd-side-{seed}-{j}').randrange(2)
    disjoint = [i for i,p in enumerate(pairs) if not set(p).intersection(pairs[j])]
    own = sources[j]
    foreign = tuple(sources[Random(f'jd-alien-{seed}-{j}-{i}').choice(disjoint)][i] for i in range(2))
    yield own
    yield tuple(v['invert'](row) if i==k else row for i,row in enumerate(own))
    yield tuple(foreign[i] if i==k else row for i,row in enumerate(own))
    yield foreign
    yield (own[0],)
    yield (own[0],)
    yield ()


def vectors(row,sources,history,beta):
    values = c['assess'](v['describe'](row,sources,history),beta) if sources else []
    own = normal(row)
    ext = c['blend'](row,sources,[0,*values])
    return own,normal(ext),list(map(abs,values)),tuple(1000*a+b for a,b in zip(own,ext,strict=True))


def blend(left,right,k):
    if not any(right):
        k=1000
    return tuple(k*(a-b)+1000*b for a,b in zip(left,right,strict=True))


def scenario(history,beta):
    first,held,probes=history
    all_examples = first+held
    base = ridge(first)
    full = ridge(all_examples)
    def create(sources):
        u,w,_,_=vectors(base,sources,first,beta)
        if not any(w):
            w=u
        votes=[(int(sign(u,x)<0),int(sign(w,x)<0)) for x,_ in held]
        scores={k:rate(blend(u,w,k),held) for k in GRID}
        pick=max(scores,key=scores.get)
        own,external,masses,ja=vectors(full,sources,all_examples,beta)
        direction=external if any(external) else own
        angle=cos(own,direction)
        corr=avg([100-200*(a!=b) for a,b in votes])
        count=len(all_examples)
        size=rnd(100*count,count+16)
        prior=rate(direction,all_examples)
        support=rnd(avg(masses),10)
        span=rnd(max(masses)-min(masses),10) if masses else 0
        fields=(100,size,scores[0],scores[1000],corr,angle,prior,support,span,rnd(pick,10),
                size*angle//100,(scores[1000]-scores[0])*size//100,angle*support//100,
                100//max(1,len(masses)),prior*size//100)
        return (own,external,fields,pick,votes,ja)
    return create


def train(x,y,beta):
    n=15
    gram=[[2000000*int(i==j) for j in range(n)]+[0] for i in range(n)]
    conflicts=0
    for seed in range(27568,27576):
        _,_,sources,lessons=material(x,y,seed)
        for j,levels in enumerate(lessons):
            for history in levels:
                model=scenario(history,beta)
                for inputs in list(choices(seed,j,sources))[:5]:
                    own,external,f,*_=model(inputs)
                    correct=[sign(own,z)==target for z,target in history[-1] if any(external) and sign(own,z)!=sign(external,z)]
                    conflicts += len(correct)
                    for i,value in enumerate(f):
                        gram[i][-1] += value*sum(correct)*10**9
                        for k,b in enumerate(f):
                            gram[i][k] += value*b*len(correct)
    return ref['io']['solve'](gram),conflicts


def trial(data,seed,beta,model):
    x,y,exam,gold=data
    slots,origins,sources,lessons=material(x,y,seed)
    bank={}
    for j,levels in enumerate(lessons):
        for count,history in zip((5,21),levels,strict=True):
            rebuild=scenario(history,beta)
            for k,inputs in enumerate(choices(seed,j,sources)):
                own,ext,features,pick,votes,ja=rebuild(inputs)
                part=min(1000,max(0,rnd(sumprod(model,features),10**6))) if any(ext) else 1000
                rows=[blend(own,ext,ratio) for ratio in [part,*GRID,pick]]+[ja]
                bank[count,j,k]=(rows,part,pick,votes,features)
    rare=Random(f'jd-rare-{seed}').choice(range(10))
    mix=[None]*45
    for rank,j in enumerate(Random(f'jd-mix-{seed}').sample(range(45),45)):
        mix[j]=(21 if rank%2==0 and rare not in pairs[j] else 5,rank%7)
    configs=[(f'{count}-{mode}',[(count,k)]*45)
             for count in (5,21) for k,mode in enumerate(NAMES)]+[('mixed',mix)]
    for name,layout in configs:
        active=[bank[count,j,k] for j,(count,k) in enumerate(layout)]
        groups,parts,picks,votes,signals=zip(*active,strict=True)
        changed={i for i,(_,k) in enumerate(layout) if k!=0}
        weights=list(zip(*groups,strict=True))
        _,score=c['report'](groups,origins,exam,gold,changed,rare)
        yield [seed,name,digest(slots),digest((weights,votes,signals,layout)),score,parts,picks,rare]


def check(raw,path=None):
    observed=json.loads(raw)
    beta=c['frozen']()
    data=c['images'](path,500,700)
    if path is None:
        model,conflicts=train(*data[:2],beta)
        start=27576
    else:
        source=(HERE/'jd.json').read_bytes()
        if sha256(source).hexdigest()!=FROZEN:
            raise ValueError('changed fit')
        fitted=json.loads(source)
        model,conflicts=fitted['model'],fitted['conflicts']
        start=27584
    expected=dict(schema='vw-share-1',published=0,fit=c['FIT'],arms=ARMS,model=model,conflicts=conflicts,
                  dataset='uci' if path is None else 'mnist',size=697 if path is None else 2000,rows=[])
    if (type(observed) is not dict or type(observed.get('rows')) is not list
            or len(observed['rows'])!=120 or wire({**observed,'rows':[]})!=wire(expected)):
        raise ValueError('JD manifest or fit mismatch')
    for seed in range(start,start+8):
        for row in trial(data,seed,beta,model):
            if wire(row)!=wire(observed['rows'][len(expected['rows'])]):
                raise ValueError(f'JD mismatch at {seed}, {row[1]}')
            expected['rows'].append(row)
    if wire(expected)+b'\n'!=raw:
        raise ValueError('noncanonical JD')
    print('JD OK',expected['dataset'],len(expected['rows']),'schools x conditions',conflicts,'conflicts')


if __name__=='__main__':
    if len(sys.argv)>3:
        raise SystemExit('usage: verify_jd.py [record [digits.npz]]')
    check((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'jd.json').read_bytes(),
          sys.argv[2] if len(sys.argv)>2 else None)
