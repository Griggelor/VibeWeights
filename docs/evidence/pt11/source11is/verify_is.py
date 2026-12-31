"""Reconstruct IS/IT with integer arithmetic, old reference implementations and no learner."""
from hashlib import sha256
import json
from math import isqrt, sumprod
from pathlib import Path
from random import Random
import runpy

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'effort11hy'
io=runpy.run_path(str(OLD/'verify_io.py'))
W,wire,normal,rnd,bits,gp,lin,proj,solve,lessons,mix = (io[k] for k in (
    'W','wire','normal','rnd','bits','gp2','linear','projection','solve','lessons','reweight'))
U=10**6
ARMS='source fixed mistakes drop_first own gp2 if ip iq gate_if mean after_one after_both'.split()


def digest(fields):
    return sha256(wire(fields)).hexdigest()


def ridge(records):
    a,b=zip(*records,strict=True)
    cols=list(zip(*a,strict=True))
    A=[]
    for i,r in enumerate(cols):
        row=[A[j][i] for j in range(i)]+[sumprod(r,c) for c in cols[i:]]
        row[i]+=2000000
        A.append(row+[U*sumprod(r,b)])
    return solve(A)


def course(seed,w,size,dist,large,fault):
    def rng(label,local=True):
        return Random(f'is-{label}-{seed}'+(f'-{w}' if local else ''))
    n=rng('truth')
    allowed=(1,1,1,2,4,8,16) if dist=='tail' else range(1,8)
    base,different,wrong=[tuple(n.choice([-1,1])*n.choice(allowed) for _ in range(size)) for i in range(3)]
    def length(k):
        return rnd(k*size,9) if large else k
    rare=rng('rare',False).choice(W)
    count=length(4 if rare==w else 12)
    mode=seed%8 if w in rng('change',False).sample(W,2) else 0
    target=base
    if mode in (1,4):
        target=tuple(-k for k in base)
    if mode==3:
        p=rng('axis').randrange(size)
        target=base[:p]+(-base[p],)+base[p+1:]
    if mode in (2,5,7):
        target=different
    width=164 if size==23 else 64
    draw=rng('slots').sample(range(2**size),512 if size==23 else 256)
    def part(i,k):
        return tuple(tuple(2*int(v)-1 for v in reversed(format(number,f'0{size}b'))) for number in draw[i:i+k])
    practice=lessons(part(42,length(6)),base)
    bad=rng('order').randrange(2) if fault and w in rng('bad',False).sample(W,2) else -1
    donors=tuple(lin(*zip(*lessons(part(90+width*i,length(64)),wrong if i==bad else base),strict=True))
                 for i in range(2))
    skip=rng('disturb').sample(range(count),count//4)
    observed=[]
    for j,x in enumerate(part(58,count)):
        start,finish=sumprod(x,base),sumprod(x,target)
        if mode==5:
            v=(count-j-1)*start+(j+1)*finish
        else:
            v=start if j<count//3 or (mode==4 and j>=2*count//3) else finish
        # Perturbation affects every activity, even the ones without a rule change.
        label=1-2*int(v<0)
        if j in skip:
            if seed%8==6:
                label=-label
            if seed%8==7:
                label=None
        observed.append((x,label))
    return (practice,donors,tuple(observed),base,base if mode==4 else target,bad,
            rare,part(0,24),part(24,6),part(30,4),part(34,8))


def avg(items):
    return rnd(sum(items),len(items)) if items else 0


def cos(u,v):
    m=isqrt(sumprod(u,u)*sumprod(v,v)*U)
    return rnd(rnd(U*sumprod(u,v),m),10) if m else 0


def sign(row,x):
    return 1-2*int(sumprod(row,x)<0)


def rate(row,events):
    return avg([100*sign(row,x)*y for x,y in events])


def axis(samples):
    return lin(*zip(*samples,strict=True))


def combine(first,donors,values):
    return lin([normal(axis(first)),*map(normal,donors)],[250,*values])


def evidence(first,donors,events):
    joint=combine(first,donors,[1000]*len(donors))
    omit=[combine(first,donors,[1000*int(i!=j) for j in range(len(donors))]) for i in range(len(donors))]
    data=[v for v in events if v[1] is not None]
    features=[]
    for i,r in enumerate(donors):
        u=rate(r,first)
        v=cos(r,axis(first))
        w=avg([cos(r,other) for j,other in enumerate(donors) if j!=i])
        z=rate(r,data)
        delta=avg([50*y*(sign(joint,x)-sign(omit[i],x)) for x,y in data])
        early=rate(r,data[:len(data)//3])
        cross=[a*b//100 for a,b in [(u,u),(v,v),(w,w),(u,w),(v,w),(z,w),(z,u)]]
        features.append((100,u,v,w,z,delta,early,*cross,abs(z),early*u//100))
    trace=[bits(sign(v,x)<0 for v in (joint,*donors,*omit)) for x,_ in events]
    return features,joint,omit,trace


def credits(params,feat):
    return tuple(min(1000,max(0,rnd(sumprod(params,f),U))) for f in feat)


def transform(first,donors,events,values,with_if=False):
    base=normal(combine(first,donors,values))
    data=[p for p in events if p[1] is not None]
    n=len(data)
    marks=[100*y*sign(base,x) for x,y in data]
    ratio,older,tail,last=map(avg,[marks,marks[:n//3],marks[n//3:],marks[-max(1,n//3):]])
    steps=[tuple(y*v for v in x) for x,y in data]
    zero=(0,)*len(base)
    def total(seq):
        return tuple(map(sum,zip(*seq,strict=True))) if seq else zero
    warm=base
    neg=tuple(-a for a in base)
    cool,cold=neg,zero
    mass=(4,8,1,1,1,1)
    def panel(i):
        return base,warm,neg,cool,cold,total(steps[max(i-4,0):i])
    for i,step in enumerate(steps):
        if with_if:
            x,y=data[i]
            mass=mix(mass,(sign(r,x)==y for r in panel(i)),384)
            cool,cold=proj(cool,step),proj(cold,step)
        warm=proj(warm,step)
    entire,part=total(steps),total(steps[n//3:])
    context=[100,100//(1+n),100*(len(events)-n)//max(1,len(events)),rate(base,first),
             ratio,older,tail,last,abs(ratio),abs(tail),abs(last),
             ratio*ratio//100,tail*tail//100,last*last//100,older*tail//100,tail*last//100,
             100*(tail<=-75),100*(last==-100),100*(tail==100),100*(ratio>=75),100*(n<=4),
             avg(marks[-2:]),cos(base,entire),cos(base,part)]
    errors=total([step for step,m in zip(steps,marks,strict=True) if m<0])
    rows=[base,warm,normal(entire),normal(part),normal(total(steps[-3:])),normal(errors)]
    design=tuple(tuple(rnd(c*z,100000) for z in col for c in context) for col in zip(*rows,strict=True))
    return design,lin(tuple(map(normal,panel(n))),mass) if with_if else None


def learn():
    records=[]
    for seed in range(26008,26264):
        for w in W:
            first,donors,visits,a,b,*_,probes=course(seed,w,9,'flat',False,seed//8%2)
            fields,full,omit,_=evidence(first,donors,visits)
            for x,y in lessons(probes,a):
                for f,q,without in zip(fields,donors,omit,strict=True):
                    score=y*(1000*sign(q,x)+250*(sign(full,x)-sign(without,x)))
                    records.append((f,score))
    gates=ridge(records)
    pairs=[]
    for seed in range(26264,26520):
        for w in W:
            first,donors,visits,a,b,*_,probes=course(seed,w,9,'flat',False,seed//8%2)
            amounts=credits(gates,evidence(first,donors,visits)[0])
            tables=[tuple(zip(*transform(first,donors,visits,q)[0],strict=True)) for q in (amounts,(1000,1000))]
            for x,y in lessons(probes,b):
                pairs.append(([tuple(sumprod(x,col) for col in table) for table in tables],1000*y))
    return (gates,*(ridge((rows[j],y) for rows,y in pairs) for j in range(2)),(digest(records),digest(pairs)))


def exercise(seed,cell,fault,model,params):
    gates,adapt,fixed=model
    table,goals,tests,past,details,display={}, {}, {}, {}, [], []
    for w in W:
        initial,sources,visits,a,b,bad,rare,exam,prior,more,_=course(seed,w,*cell,fault)
        tests[w]=iter(exam+prior)
        goals[w],past[w]=b,a
        features,_,_,trace=evidence(initial,sources,visits)
        grant=credits(gates,features)
        def output(offers,path,values,rule):
            return tuple(sumprod(z,rule) for z in transform(initial,offers,path,values)[0])
        inputs,bank=transform(initial,sources,visits,grant,True)
        primary=tuple(sumprod(z,adapt) for z in inputs)
        records=initial+tuple(p for p in visits if p[1] is not None)
        count=tuple(1000*int(rate(row,records)>0) for row in sources)
        rivals=[output(sources,visits,c,fixed) for c in ((1000,1000),count,(0,1000))]
        own=normal(axis(initial))
        for x,y in records[len(initial):]:
            own=proj(own,tuple(v*y for v in x))
        learned=axis(records)
        simple=lin(tuple(map(normal,(learned,*sources))),(1,1,1))
        baseline=io['simulate'](initial,sources,visits,params)[0]
        events=visits+tuple(lessons(more,b))
        gone=Random(f'is-cut-{seed}-{w}').randrange(2)
        later=[]
        for kept in ((sources[1-gone],),()):
            updated=credits(gates,evidence(initial,kept,events)[0])
            later.append(output(kept,events,updated,adapt))
        table[w]=(primary,*rivals,own,gp(learned,len(records),sources),
                  baseline[1],baseline[3],baseline[4],bank,simple,*later)
        details.append((bad,grant,int(a!=b),trace,gone,credits(gates,evidence(initial,sources,events)[0])))
        display.append((bad,*grant,int(a!=b)))
    single=[w for w in W for _ in range(6)]
    names=single+[w for omit in W for _ in range(6) for w in W if omit!=w]+single
    points=[next(tests[w]) for w in names]
    correct=[int(sumprod((past if i>=96 else goals)[w],x)<0) for i,(w,x) in enumerate(zip(names,points,strict=True))]
    heads=[[(w,table[w][i]) for w in sorted(W)] for i in range(len(ARMS))]
    answers=[[int(sumprod(table[w][i],x)<0) for w,x in zip(names,points,strict=True)]
             for i in range(len(ARMS))]
    masks=[format(bits(p==q for p,q in zip(row,correct,strict=True)),'030x') for row in answers]
    return (seed,W.index(rare),display,masks,len(wire(['gm-linear-1',heads[0]])),digest((details,heads))),answers


def check(document):
    raw=(OLD/'io.json').read_bytes()
    params=json.loads(raw)['fit']
    gates,motion,control,marks=learn()
    model=gates,motion,control
    groups=[]
    for size in (9,23):
        for dist in ('flat','tail'):
            for large in ([False,True] if size==23 else [False]):
                cell=size,dist,large
                after={}
                for fault in (False,True):
                    rows,answers=[],[]
                    for i in range(26520,26584):
                        row,forecasts=exercise(i,cell,fault,model,params)
                        if after.setdefault(i,forecasts[-1])!=forecasts[-1]:
                            raise ValueError('donor persisted after full revocation')
                        rows.append(row)
                        answers.append(forecasts)
                    groups.append((cell,fault,rows,digest(answers)))
    expected=dict(schema='vw-source-1',published=0,base=sha256(raw).hexdigest(),
                  marks=marks,gates=gates,motion=motion,control=control,arms=ARMS,groups=groups)
    if wire(expected)+b'\n'!=document:
        raise ValueError('discrepancy in reconstructed IS / IT data')
    print('IS and IT verified. 768 courses, 6144 withdrawals')


if __name__=='__main__':
    check((HERE/'is.json').read_bytes())
