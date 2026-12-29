"""Recompute the GO selector, all 3 x 7 policy outcomes and the replay digest.

Standard library only. Use rational regression and the independent GG2 and
GK references. Synthetic latent demands are used only inside this grader.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).parent
gk = runpy.run_path(str(HERE/'verify_gk.py'))
gg = gk['gg']
WORDS = gg['WORDS']
ACTIONS = gg['ACTIONS']
WORLDS = ('shared','conflict','independent')
ARMS = ('select','local','smooth','team','equal','foreign','gap')
U = 1000000
wire = gg['wire']
digest = gg['digest']


def require(ok):
    if not ok:
        raise ValueError('inconsistent GO experiment')


def rnd(a,b):
    v,r = divmod(abs(a),b)
    return (v+(r*2>=b))*(-1 if a<0 else 1)


def norm(v):
    return [rnd(x*U,sum(map(abs,v)) or 1) for x in v]


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def teach(model,s,w,main):
    rows = []
    for i in range(6):
        rng = Random(f'gg2-{s}-{w}-{i}-False')
        hot = main ^ (rng.randrange(8)==0)
        valid = [rng.randrange(4)>0 for _ in range(2)]
        sizes = [rng.randrange(4,6),rng.randrange(1,4)]
        shown = [[rng.randrange(2) for _ in range(5)] for _ in range(2)]
        a = Random(f'gg2-ask-{s}-{w}-{i}').randrange(2)
        r = sum(shown[a][:sizes[int(hot!=a)]]) if valid[a] else 0
        rows.append((w,ACTIONS[a],r))
    return gg['score'](model,rows,w)


def trial(seed,model,policy):
    demand = Random(f'gk-need-{seed}').sample([1,1,2,4],4)
    start = Random(f'gk-gap-{seed}').sample(WORDS,4)[1:]*2
    data = []
    seen = Counter()
    for i in range(14):
        w = start[i] if i<6 else gk['choose'](policy,model,data,demand)
        data.append(gg['lesson'](seed,'both',w,seen[w]))
        seen[w] += 1
    counts = [seen[w] for w in WORDS]
    scores = [gg['scores'](model,data,w) for w in WORDS]
    local = [r[-1] for r in scores]
    smooth = [r[-2] for r in scores]
    bad = Random(f'go-bad-{seed}').choice(WORDS)
    suppliers = {}
    targets = [(i,gg['outcomes'](seed,WORDS[i],k,'both',True))
               for i,n in enumerate(demand) for k in range(n)]
    for world in WORLDS:
        joint = [rnd(u,4) for u in norm(local)]
        pool = [0]*4
        for s in range(100000+3*seed,100003+3*seed):
            v = []
            for w in WORDS:
                origin = s if world=='independent' else seed
                main = Random(f'gg2-need-{origin}-{w}').randrange(2)
                if world=='conflict' and w==bad:
                    main = 1-main
                if (s,w,main) not in suppliers:
                    suppliers[s,w,main] = teach(model,s,w,main)
                v.append(suppliers[s,w,main])
            confidence = rnd(U*max(0,dot(local,v))**2,dot(local,local)*dot(v,v) or 1)
            for i,t in enumerate(norm(v)):
                joint[i] += rnd(t*confidence,U)
                pool[i] += t
        mix = [a+b for a,b in zip(pool,norm(local),strict=True)]
        fill = [local[i] if counts[i] else pool[i] for i in range(4)]
        features = {}
        for i in range(4):
            a,b,n = local[i],joint[i],counts[i]
            if (a<0)==(b<0):
                continue
            alignment = sum((1 if local[k]*pool[k]>0 else -1)
                            for k in range(4) if i!=k and local[k]*pool[k])
            d = (-1 if b<0 else 1)*pool[i]
            features[i] = [100,min(200,20*n),100*int(not n),rnd(abs(a),10000),rnd(abs(b),10000),
                           rnd(d,10000),25*alignment,100*int(not a),100*int(not b),rnd(d*alignment,40000)]
        yield world,demand,counts,targets,features,[local,smooth,joint,mix,pool,fill]


def calibrate(models):
    samples = []
    for seed in range(30000,30192):
        for world,_,_,targets,x,heads in trial(seed,*models):
            rng = Random(f'go-probe-{seed}-{world}')
            for i,options in targets:
                action = rng.randrange(2)
                if i in x:
                    samples.append((x[i],action==int(heads[2][i]<0),options[action][1]))
    rows = [(x,(2*int(follow)-1)*2*(v-1)) for x,follow,v in samples]
    return len(rows),digest(samples),gg['solve'](rows,100)


def verify(name,starts,models,cal):
    data = json.loads((HERE/(name+'.json')).read_bytes())
    require(data['gg2']==gg['PIN'] and data['gk']==gk['PIN'] and tuple(data['arms'])==ARMS
            and data['schema']=='vw-go-1' and data['published']==0
            and (data['samples'],data['training'],data['weights'])==cal
            and data['costs']==dict(local=28,foreign=144,exam=16))
    outputs = []
    sums = {w:{a:[0]*7 for a in ARMS} for w in WORLDS}
    rows = []
    for seed in starts:
        for world,demand,counts,targets,x,heads in trial(seed,*models):
            take = [i for i in x if dot(x[i],cal[2])>0]
            local = heads[0]
            selected = [heads[2][i] if i in take else local[i] for i in range(4)]
            records = []
            for v in [selected]+heads:
                choice = [int(v[i]<0) for i,_ in targets]
                outputs.append(choice)
                right = new = lost = changed = 0
                for a,(i,options) in zip(choice,targets,strict=True):
                    right += options[a][0]
                    if a!=int(local[i]<0):
                        changed += 1
                        new += options[a][0]
                        lost += options[1-a][0]
                records.append([sum(a*2**j for j,a in enumerate(choice)),right,changed,new,lost])
            for a,r in zip(ARMS,records,strict=True):
                delta = records[0][1]-r[1]
                for i,value in enumerate(r[1:]+[delta,delta>0,delta<0]):
                    sums[world][a][i] += value
            rows.append([seed,world,demand,counts,take,records])
    passed = all(d>0 and w>l for _,_,_,_,d,w,l in list(sums['shared'].values())[1:]) and all(
        sums[world]['local'][4]>=0 for world in WORLDS[1:])
    require(wire(rows)==wire(data['rows']) and digest(outputs)==data['replay']
            and wire(sums)==wire(data['summary']) and passed is data['passed'])
    print(name,len(starts),cal[0],'OK')


if __name__=='__main__':
    models = []
    for name,p in [('partial11gg2',gg['PIN']),('syllabus11gk',gk['PIN'])]:
        raw = (HERE/(name+'.json')).read_bytes()
        require(sha256(raw).hexdigest()==p)
        models.append(json.loads(raw)['model'])
    cal = calibrate(models)
    verify('cross11go',range(30192,30320),models,cal)
    verify('repeat11go',range(30320,30576),models,cal)
