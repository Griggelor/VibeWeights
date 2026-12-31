"""Reconstruct the HY series without importing the learner or NumPy."""
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'choice11ht'
hx = runpy.run_path(str(OLD/'verify_hx.py'))
ht = hx['ht']
W, wire, digest, X, gh, gp, rnd, dot = (ht[k] for k in ('W','wire','digest','X','gh','gp','rnd','dot'))
CASES = ('stable','abrupt','novel','axis','return','gradual','noise','missing')
TYPES = ('nonuniform','sparse')
POLICIES = 'priority project bank economy periodic mistakes hl ht hx free'.split()
CAPS = [2,0,0,0,2,2,4,4,4,4]


def fit(training):
    # Solve all four ridge systems jointly with exact fractions.
    rows = [list(x)+[1000000*(v-a[0]) for v in a[1:]]
            for _,_,samples in training for x,a in samples]
    if len(rows)!=512:
        raise ValueError('incomplete training')
    cols = list(zip(*rows,strict=True))
    matrix = [[Fraction(dot(x,y)+40000*(i==j)) for j,y in enumerate(cols)]
              for i,x in enumerate(cols[:20])]
    for i,row in enumerate(matrix):
        row[:] = [v/row[i] for v in row]
        for j,r in enumerate(matrix):
            if i!=j:
                r[:] = [a-b*r[i] for a,b in zip(r,row,strict=True)]
    return [list(map(round,c)) for c in zip(*(r[20:] for r in matrix),strict=True)]


def scenario(seed,family,case,data,visits):
    changed = [] if case in ('stable','noise') else Random(f'ht-turn-{seed}').sample(W,2)
    truth,streams = dict(data[1]),{}
    for w in W:
        start = data[1][w]
        flip = tuple(-z for z in start)
        target = start
        if w in changed:
            if case in ('abrupt','return'):
                target = flip
            elif case=='axis':
                active = [i for i in range(9) if start[i]!=0]
                at = Random(f'hy-axis-{seed}-{w}').choice(active)
                target = start[:at]+(-start[at],)+start[at+1:]
            else:
                phase = 0
                while target==start or case!='gradual' and target==flip:
                    phase += 1
                    target = ht['hl']['rules'](seed,family,phase)[w]
        truth[w] = start if case=='return' else target
        raw = ht['lessons'](start,target,visits[w],case)
        n = len(raw)
        affected = Random(f'hy-mask-{seed}-{w}').sample(range(n),n//4)
        inputs = []
        for j,(i,bit) in enumerate(raw):
            if case=='return' and j>=2*n//3:
                bit = int(dot(start,X[i])<0)
            if j in affected:
                if case=='noise':
                    bit ^= 1
                elif case=='missing':
                    bit = None
            inputs.append((i,bit))
        streams[w] = tuple(inputs)
    return truth,streams,ht['bits'](w in changed for w in W)


def move(v,z):
    residual = max(0,125000-dot(v,z))
    return [a+rnd(b*residual,9) for a,b in zip(v,z,strict=True)]


@lru_cache(maxsize=256)
def bank(initial,offered,stream,gp2,trained):
    contacts = tuple((i,y) for i,y in stream if y is not None)
    _,panel = ht['course'](initial,offered,contacts,gp2)
    prior = gh['norm']([-v for v in panel[7]])
    reverse = [-a for a in prior]
    warm,other,cold = prior,reverse,[0]*9
    importance = [4,8,1,1,1,1]
    voting,history,errors = [],[],[]
    for i,truth in (*stream,(None,None)):
        recent = [sum(column) for column in zip(*history[-4:])] if history else cold
        proposals = [prior,warm,reverse,other,cold,recent]
        aggregate = ht['mix']([gh['norm'](p) for p in proposals],importance)
        if i is None:
            break
        votes = [int(dot(v,X[i])<0) for v in (*proposals,aggregate)]
        voting.append(votes[-1])
        if truth is None:
            continue
        error = [x^truth for x in votes]
        errors.append(error)
        updated = [v*(3-2*e) for v,e in zip(importance,error[:6],strict=True)]
        importance = [rnd((378*v+sum(updated))*1000000,384*sum(updated)) for v in updated]
        z = tuple((-1)**truth*x for x in X[i])
        history.append(z)
        warm,other,cold = (move(p,z) for p in (warm,other,cold))

    def rates(block):
        return [100*sum(c)//len(block) for c in zip(*block)] if block else [0]*7
    n = len(contacts)
    short = rates(errors[-4:])
    a = short[0]
    features = [100,100//(1+n),100*(len(stream)-n)//len(stream),
                *rates(errors),*short,a*a//100,100*(a>=75),100*(a==100)]
    if tuple(warm)!=tuple(panel[8]):
        raise ValueError('divergent projection')
    trace = ht['course'](initial,offered,contacts,gp2)[0][0]
    mistakes = [[((v>>j)&1)^answer for j in range(9)]
                for v,(_,answer) in zip(trace,contacts,strict=True)]
    forecast = hx['predict'](panel,trained,mistakes)
    return features,ht['bits'](voting),(warm,aggregate,panel[5],panel[11],forecast),n+1


def trial(seed,family,case,prep,gp2,trained,coef=None,*,mixed=False):
    data,initial,sources,visits,rare = prep
    truth,streams,changed = scenario(seed,family,case,data,visits)
    stages = {w:bank(initial[w],sources[w],streams[w],gp2,trained) for w in W}
    choices = [stages[w][1] for w in W]
    if coef is None:
        samples = []
        for w in W:
            indices = sorted(set(range(512))-set(data[0][w])-set(visits[w]))
            if mixed:
                Random(f'ij-sample-{seed}-{w}').shuffle(indices)
            indices = indices[:8]
            hits = [sum((dot(v,X[i])<0)==(dot(truth[w],X[i])<0) for i in indices) for v in stages[w][2]]
            samples.append([stages[w][0],hits])
        return seed,choices,samples

    scores = {w:[0]+[dot(stages[w][0],row) for row in coef] for w in W}
    best = {w:max(range(5),key=scores[w].__getitem__) for w in W}
    simple = {w:int(scores[w][1]>0) for w in W}
    gain = {w:data[3][w]*(max(scores[w])-max(scores[w][:2])) for w in W}
    bills,plans,masks = [],[],[]
    target = gp['predict'](truth,data[-1])
    for arm in POLICIES:
        order = sorted(W)
        if arm=='priority':
            order.sort(key=lambda w:-gain[w])
        elif arm=='mistakes':
            order.sort(key=lambda w:-stages[w][0][4])
        elif arm=='periodic' and seed%2:
            order = order[2:]+order[:2]
        route = {}
        for w in W:
            if arm in ('project','bank','hl','ht','hx'):
                route[w] = ('project','bank','hl','ht','hx').index(arm)
            elif arm=='economy' or arm!='free' and w not in order[:2]:
                route[w] = simple[w]
            else:
                route[w] = best[w]
        bill = sum(stages[w][3] for w in W if route[w]>=2)
        bills.append([sum(route[w]*5**k for k,w in enumerate(W)),bill])
        head = {w:stages[w][2][route[w]] for w in W}
        if arm=='priority':
            size = len(wire(['gm-linear-1',sorted(head.items())]))
        decisions = gp['predict'](head,data[-1])
        plans.append(decisions)
        masks.append(format(ht['bits'](x==y for x,y in zip(decisions,target,strict=True)),'024x'))
    return (seed,family,case,W.index(rare),changed,choices,bills,masks,size),plans


def reconstruct(mixed=False):
    base = (OLD/'ht.json').read_bytes()
    trained = tuple(map(tuple,hx['regress'](json.loads(base))))
    gp2 = ht['coefficients']()
    training = []
    for i in range(25216,25344):
        f = TYPES[i%2]
        training.append(trial(i,f,CASES[i//2%8],ht['prepare'](i,f),gp2,trained,mixed=mixed))
    coef = fit(training)
    if mixed:
        old = (HERE/'hy.json').read_bytes()
        legacy = json.loads(old)['coefficients']
    rows,checks = [],[]
    for f in TYPES:
        answers = []
        for i in (range(25964,25996) if mixed else range(25344,25376)):
            prep = ht['prepare'](i,f)
            for case in CASES:
                row,plans = trial(i,f,case,prep,gp2,trained,coef)
                if mixed:
                    other,prior = trial(i,f,case,prep,gp2,trained,legacy)
                    row[6].append(other[6][0])
                    row[7].append(other[7][0])
                    plans.append(prior[0])
                rows.append(row)
                answers.append(plans)
        checks.append(digest(wire(answers)))
    return dict(schema='vw-sample-1' if mixed else 'vw-effort-1',published=0,
                base=digest(old if mixed else base),training=training,
                coefficients=coef,arms=POLICIES+(['original'] if mixed else []),
                limits=CAPS+([2] if mixed else []),rows=rows,checks=checks)


if __name__=='__main__':
    expected = wire(reconstruct())+b'\n'
    if (HERE/'hy.json').read_bytes()!=expected:
        raise ValueError('different paid HY experiment')
    print('HY IF IJ verified 128 training and 512 test courses')
