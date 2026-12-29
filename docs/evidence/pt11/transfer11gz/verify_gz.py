"""Rebuild directional votes by enumerating the finite rule set. No trained code."""
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'selection11gp'
f = runpy.run_path(str(OLD/'verify_gp2.py'))
gp,gh,wire,digest,W = (f[k] for k in ('gp','gh','wire','digest','WORDS'))
X = tuple(gh['x'](i) for i in range(512))
BASE = 'cc4ef8ed39f85f700d0e4477b5f1f17333c94a786b885b506392b38357e56b22'
WORLDS = ('aligned','shared','partial','unrelated','mixed')
PANEL = 'start target gp2 mean gh no_source belief first margin active complete stop rule chosen'.split()
DRIFT = 'retain sum private recent adaptive'.split()
RELAY = 'private direct echo relay without_a without_b remove_relay'.split()


@lru_cache(maxsize=1024)
def scores(signs):
    known = sum((x!=0)<<j for j,x in enumerate(signs))
    positive = sum((x>0)<<j for j,x in enumerate(signs))
    size = known.bit_count()
    odds = [(2*4**h+8*4**(size-h))*(1<<size)+5**(size+1) for h in range(size+1)]
    return tuple(odds[((j^positive)&known).bit_count()] for j in range(512))


@lru_cache(maxsize=1024)
def prior(sources):
    p = (1,)*512
    for v in sources:
        mult = scores(tuple((z>0)-(z<0) for z in v))
        p = tuple(a*b for a,b in zip(p,mult))
    return p,sum(p)


@lru_cache(maxsize=512)
def sign_mask(x):
    return sum(1<<j for j in range(512) if (x^j).bit_count()<=4)


@lru_cache(maxsize=8192)
def retained(obs):
    eligible = (1<<512)-1
    for i,correct in obs:
        valid = sign_mask(i)
        eligible = eligible&~valid if correct else eligible&valid
    if eligible:
        indices = []
        while eligible:
            index = eligible.bit_length()-1
            indices.append(index)
            eligible -= 1<<index
        return 0,indices
    errors = [sum(((i^j).bit_count()>4)!=correct for i,correct in obs) for j in range(512)]
    m = min(errors)
    return m,[j for j,n in enumerate(errors) if n==m]


@lru_cache(maxsize=16384)
def evidence(obs,sources):
    misses,idx = retained(obs)
    p,total = prior(sources)
    return Fraction(sum(p[j] for j in idx),total*32**misses)


@lru_cache(maxsize=16384)
def row(obs,sources):
    idx = retained(obs)[1]
    p,_ = prior(sources)
    return tuple(sum(X[j][k]*p[j] for j in idx) for k in range(9))


def build(h,foreign):
    return {w:row(h[w],tuple(v for (_,word),v in foreign.items() if w==word)) for w in W}


def examples(ids,rule):
    return tuple((i,gh['label'](rule,X[i])) for i in ids)


def info(seed,world,data):
    slots,truth,count = data[:3]
    log = {w:examples(slots[w][396:396+count[w]],truth[w]) for w in W}
    if world in ('aligned','shared'):
        return log,gp['market'](seed,world,data)[0]
    foreign = {}
    for i,source in enumerate('AB'):
        keep = Random(f'gz-skills-{seed}-{i}').sample(W,2)
        rules = {}
        for w in W:
            r = Random(f'gz-{seed}-{world}-{i}-{w}')
            if world=='partial':
                rules[w] = tuple(z*(-1)**(r.randrange(5)==0) for z in truth[w])
            elif world=='unrelated' or world=='mixed' and w not in keep:
                rules[w] = X[r.randrange(512)]
            else:
                rules[w] = truth[w]
        for w,v in gp['signed'](seed,rules,slots,i).items():
            foreign[source,w] = v
    return log,foreign


def pilot(log,offers):
    w = max(log,key=lambda k:len(log[k]))
    first = {k:v for k,v in offers.items() if k[1]==w}
    a,b = first.values()
    pa,pb = [[gh['label'](v,X[i]) for i,_ in log[w]] for v in (a,b)]
    lo,hi = sorted(sum(bit==out for bit,(_,out) in zip(pred,log[w])) for pred in (pa,pb))
    same = sum(x==y for x,y in zip(pa,pb))
    axes = sum((x>0)==(y>0) for x,y in zip(a,b))
    return first,(1,lo,hi,same,axes,abs(2*lo-8),lo*hi,same*axes)


def teach(data,log,foreign,policy='active'):
    slots,truth,_,need = data[:4]
    h = log.copy()
    trace = []
    for t in range(len(foreign),10):
        w = min(sorted(W),key=lambda k:-Fraction(need[k],5+len(h[k])))
        pool = slots[w][404+3*t:407+3*t]
        v = tuple(values for (_,word),values in foreign.items() if word==w)
        if policy=='margin':
            coefficient = [sum(c) for c in zip(gh['norm'](local(h)[w]),*map(gh['norm'],v))]
            chosen = min(pool,key=lambda i:abs(f['dot'](coefficient,X[i])))
        elif policy=='active':
            p,_ = prior(v)
            idx = retained(h[w])[1]
            chosen = min(pool,key=lambda i:abs(sum(p[j] if (i^j).bit_count()<=4 else -p[j] for j in idx)))
        else:
            chosen = pool[0]
        h[w] += examples([chosen],truth[w])
        trace.append(3*W.index(w)+pool.index(chosen))
    return h,bytes(trace).hex()


def local(log):
    return {w:tuple(sum(X[i][k]*(-1)**a for i,a in log[w]) for k in range(9)) for w in W}


def more(data,log):
    return {w:log[w]+examples(data[0][w][434:438],data[1][w]) for w in W}


def training(seeds):
    samples,fit = [],[]
    for seed in seeds:
        data = gp['materials'](seed)
        for world in WORLDS:
            log,offers = info(seed,world,data)
            small,x = pilot(log,offers)
            bought = bool(Random(f'gz-teach-{seed}-{world}').randrange(2))
            received = offers if bought else small
            final = build(teach(data,log,received)[0],received)
            tasks = data[-1][:24]
            correct = sum(a==b for a,b in zip(gp['predict'](final,tasks),gp['predict'](data[1],tasks)))
            samples.append((x,bought,correct,24))
            fit.append((x,(2*correct-24)*(1 if bought else -1)))
    return samples,f['gg']['solve'](fit,1,32)


def append(rows,output,header,data,heads):
    answers = [gp['predict'](h,data[-1]) for h in heads]
    output.append(answers)
    rows.append([*header,gp['masks'](data,answers)])


def primary(seeds,weights):
    raw = (OLD/'fusion11gp2.json').read_bytes()
    if digest(raw)!=BASE:
        raise ValueError('GP2 mismatch')
    beta = json.loads(raw)['weights']
    rows,replay = [],[]
    for seed in seeds:
        data = gp['materials'](seed)
        for world in WORLDS:
            log,offers = info(seed,world,data)
            small,x = pilot(log,offers)
            decision = f['dot'](x,weights)>0
            easy = sum(x[1:3])>=12
            h,path = teach(data,log,offers,'margin')
            both = h,more(data,h)
            models = [build(log,{}),build(more(data,log),{})]
            models.extend(gp['simulate'](data,offers,'target',10)[0])
            models.extend(f['head'](local(o),{k:len(v) for k,v in o.items()},offers,beta) for o in both)
            for mode in ('uniform','gh'):
                models.extend(gp['views'](mode,local(o),{k:(v,[]) for k,v in offers.items()}) for o in both)
            for foreign in ({},offers):
                models.extend(build(o,foreign) for o in both)
            paths = [path]
            for foreign,q in (({},'first'),({},'margin'),({},'active'),(offers,'active'),(small,'active')):
                h,trace = teach(data,log,foreign,q)
                models.extend((build(h,foreign),build(more(data,h),foreign)))
                paths.append(trace)
            for cond in (easy,decision):
                models.extend(models[20:22] if cond else models[22:24])
            gap = next(i for i,w in enumerate(W) if not log[w])
            append(rows,replay,[seed,world,gap,x,decision,easy,paths],data,models)
    return dict(rows=rows,replay=digest(wire(replay)))


def spare(slots,w):
    return sorted(set(range(512)).difference(slots[w]))


def change(seeds,weights):
    result,replay = [],[]
    for seed in seeds:
        data = gp['materials'](seed)
        log,offers = info(seed,'aligned',data)
        small,x = pilot(log,offers)
        buy = f['dot'](x,weights)>0
        given = offers if buy else small
        h,path = teach(data,log,given)
        turn = Random(f'hl-time-{seed}').choice([2,4,6])
        for world in ('stable','change'):
            changed = Random(f'hl-places-{seed}').sample(W,2) if world=='change' else []
            truth = {w:tuple((-1 if w in changed else 1)*z for z in v) for w,v in data[1].items()}
            long,recent,chosen = {},{},{}
            cuts = []
            for w in W:
                slots = spare(data[0],w)[:8]
                new = examples(slots[:turn],data[1][w])+examples(slots[turn:],truth[w])
                long[w] = h[w]+new
                recent[w] = new[-4:]
                rows = tuple(v for (_,word),v in given.items() if word==w)
                rank = [56*evidence(long[w],rows)]+[evidence(h[w]+new[:i],rows)*evidence(new[i:],())
                                                   for i in range(8)]
                index = rank.index(max(rank))
                cuts.append(index-1 if index else None)
                chosen[w] = row(new[index-1:],()) if index else row(long[w],rows)
            heads = [build(h,given),build(long,given),build(long,{}),build(recent,{}),chosen]
            append(result,replay,[seed,world,buy,path,turn,changed,cuts],(None,truth,data[-1]),heads)
    return dict(rows=result,replay=digest(wire(replay)))


def checksum(head):
    return digest(wire(['gm-linear-1',sorted(head.items())]))


def second(seeds):
    result,replay = [],[]
    for seed in seeds:
        for world in ('aligned','uneven'):
            data = gp['materials'](seed)
            if world=='uneven':
                for w in W:
                    magnitudes = Random(f'hp-scale-{seed}-{w}').sample([3]*4+[1]*5,9)
                    data[1][w] = tuple(a*b for a,b in zip(magnitudes,data[1][w]))
            log,offers = info(seed,world,data)
            h,path = teach(data,log,offers)
            after = more(data,h)
            first,other = ({k:r for k,r in offers.items() if k[0]==s} for s in 'AB')
            def deliver(source):
                return {('relay',w):v for w,v in build(after,source).items()}
            received = deliver(offers)
            panels,cuts = [],[]
            for n in (2,6):
                lessons = {w:examples(spare(data[0],w)[:n],data[1][w]) for w in W}
                variants = [{},offers,{**received,**first},received,deliver(other),deliver(first),first]
                heads = [build(lessons,option) for option in variants]
                cuts.extend(map(checksum,heads[4:]))
                panels.append(heads)
            append(result,replay,[seed,world,path,digest(wire(cuts))],data,[h for p in zip(*panels) for h in p])
    return dict(rows=result,replay=digest(wire(replay)))


def reconstruct():
    samples,weights = training(range(24512,24640))
    return dict(schema='vw-transfer-1',published=0,base=BASE,weights=weights,teaching=samples,
                arms=PANEL,drift=DRIFT,relay=RELAY,primary=primary(range(24640,24736),weights),
                change=change(range(24736,24832),weights),second=second(range(24832,24928)))


if __name__=='__main__':
    expected = reconstruct()
    if wire(expected)+b'\n'!=(HERE/'transfer11gz.json').read_bytes():
        raise ValueError('inconsistent directional transfer results')
    print('GZ/HD/HH/HL/HP: 640 learner outcomes, 864 trials and 1152 graph cuts verified')
