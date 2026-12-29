"""Reconstruct paired FY regressions and audit the archived margins with Python alone."""
from collections import Counter
import json
from math import fsum, isfinite
from pathlib import Path
from random import Random

import verify_fr as fr

REPORT = '435f013323f971b90fff7e7b43995a5388c798e5960a20d5e7e46bd4bb52038d'
WEIGHTS = '0a286e55434969f32c3b8efcfa58db32509d966921ddcb24f147f3ce2e95f1bd'
ARMS = ('predict','rotate','periods','latest','total','prior','list','advance')


def need(ok):
    if not ok:
        raise ValueError('inconsistent FY evidence')


def examples():
    # Simulate by latent rank and role, independently of the generator's
    # actual world names. Restore native topic order only for label rotation.
    for seed in range(496,528):
        layout = Random(seed*100000+12)
        order = list(range(4))
        layout.shuffle(order)
        topic = []
        for w in order:
            preferred = layout.randrange(2)
            topic.extend([2*w+preferred,2*w+1-preferred])
        adjacent = [topic.index((v+1)%8) for v in topic]
        prior = fr.history(seed)
        start = [x/648 for x in prior]
        kinds = fr.KINDS*4
        Random('FR-order-'+str(seed)).shuffle(kinds)
        for j,k in enumerate(kinds):
            stream = Random(f'FR-world-{seed}-{j}')
            onset, length = stream.randint(4,10),stream.randint(3,6)
            blocks = []
            for t in range(20):
                elapsed = t-onset
                chance = {'stable':0,'temporary':0<=elapsed<length,'abrupt':elapsed>=0,
                          'gradual':max(0,min(1,(elapsed+1)/length))}[k]
                row = [0]*8
                for _ in range(32):
                    flip = stream.random()<chance
                    rank = stream.choices(range(4),[1,2,5,10] if flip else [10,5,2,1])[0]
                    row[rank*2+(flip!=(stream.random()>=.8))] += 1
                    stream.randrange(20)
                blocks.append(row)
            path, smooth, run = [(prior,1.)], start, 0
            for t in range(1,20):
                observed = blocks[t-1]
                path = fr.advance(path,observed)
                run = run+1 if path[0][1]<.5 else 0
                smooth = [(v+n/32)*.5 for v,n in zip(smooth,observed,strict=True)]
                post = [fsum(p*c[i]/sum(c) for c,p in path) for i in range(8)]
                shift = fsum(abs(a-b) for a,b in zip(start,post,strict=True))*.5
                # Suffix excludes the trigger and is never part of a feature.
                target = [sum(col)/(32*(20-t)) for col in zip(*blocks[t:],strict=True)]
                for i in range(8):
                    a,b,c = start[i],post[i],smooth[i]
                    x = (1.,a,b,observed[i]/32,c,path[0][0][i]/(648+32*t),
                         a*a,b*b,c*c,a*shift,c*shift,a*run/(1+t),b*run/(1+t),
                         a*t/(4+t),c*t/(4+t))
                    yield (*x,target[i],target[adjacent[i]])


def regress():
    # Ridge with unit penalty, including the intercept. Accumulate in
    # chunks and solve both systems by pivoted elimination, without NumPy.
    matrix = [[float(i==j) for j in range(17)] for i in range(15)]
    buffer = []
    count = 0
    for sample in examples():
        buffer.append(sample)
        count += 1
        if len(buffer)==256:
            cols = list(zip(*buffer,strict=True))
            for i in range(15):
                for j in range(i,17):
                    matrix[i][j] += sum(a*b for a,b in zip(cols[i],cols[j],strict=True))
            buffer.clear()
    need(count==77824 and not buffer)
    for i in range(15):
        for j in range(i):
            matrix[i][j] = matrix[j][i]
    for i in range(15):
        p = max(range(i,15),key=lambda j:abs(matrix[j][i]))
        matrix[i],matrix[p] = matrix[p],matrix[i]
        pivot = matrix[i][i]
        need(abs(pivot)>1e-8)
        row = matrix[i] = [v/pivot for v in matrix[i]]
        for j,r in enumerate(matrix):
            if j!=i:
                matrix[j] = [a-r[i]*b for a,b in zip(r,row,strict=True)]
    return [[row[j] for row in matrix] for j in (15,16)]


def heads(obj,expected):
    need(obj['schema']=='vw-fy-pair' and len(obj['heads'])==2)
    errors = []
    for raw,values in zip(obj['heads'],expected,strict=True):
        head = json.loads(raw)
        need(head['schema']=='vw-fy-1' and set(head)=={'schema','weights'})
        weights = head['weights']
        need(len(weights)==15 and all(type(x) is float and isfinite(x) for x in weights))
        errors.append(max(abs(a-b) for a,b in zip(weights,values,strict=True)))
        need(weights==[round(x,9) for x in values])
    return errors


def margins(rows,ledger):
    need(set(rows)==set(ARMS))
    for arm,row in rows.items():
        need(len(row)==15 and all(type(n) is int and n>=0 for n in row))
        right,wrong,blank,lost,r,w,b,cost,missing,own,teach,delay,changes,old,bad = row
        need(right+wrong+blank==640*ledger['runs'] and r+w+b==ledger['rare'])
        need(r<=right and w<=wrong and b<=blank and lost<=old and old-lost<=right)
        need(right+wrong<=old+bad<=640*ledger['runs'] and row[13:]==rows['list'][13:])
        need(cost==ledger['paid'] and missing+teach<=cost and own+2*teach<=cost)
        need(delay==(0 if arm=='advance' else ledger['left']))
        need(changes<=ledger['possible'] and (arm not in ('advance','list') or changes==0))
    need(rows['list'][7:11]==rows['advance'][7:11])


def verify(data):
    need(data['fields']==fr.FIELDS and data['model']==fr.MODELS and data['forecast']==WEIGHTS)
    need(data['schema']=='vw-fy-1' and type(data['published']) is int and data['published']==0)
    need(len(data['starts'])==32 and set(data['profiles'])==set(fr.KINDS))
    groups = {k:Counter() for k in fr.KINDS}
    for seed,entry in enumerate(data['starts'],560):
        need(entry['seed']==seed and len(entry['events'])==16)
        kinds = fr.KINDS*4
        Random('FR-order-'+str(seed)).shuffle(kinds)
        ledger = Counter()
        for j,k in enumerate(kinds):
            event,n = fr.simulate(seed,j,k)
            arrival = Random(f'FY-new-{seed}-{j}').randint(6,14)
            row = entry['events'][j]
            need(len(row)==5 and fr.wire(row[:3])==fr.wire([k,event[1],arrival]))
            left,paid = row[3:]
            need(type(paid) is int and type(left) is int and 0<=paid<=6
                 and max(0,paid//2-1)<=left<=paid//2)
            for box in (ledger,groups[k]):
                box.update(runs=1,rare=n,paid=paid,left=left,possible=int(left>0))
        margins(entry['arms'],ledger)
    for k in fr.KINDS:
        margins(data['profiles'][k],groups[k])
    comparisons,totals = {},{}
    for a in ARMS:
        counts = list(map(sum,zip(*(s['arms'][a] for s in data['starts']),strict=True)))
        need(counts==list(map(sum,zip(*(r[a] for r in data['profiles'].values()),strict=True))))
        totals[a] = [counts[0]-p*counts[1] for p in (2,4,8)]
        if a!='predict':
            d = [r['predict'][0]-r[a][0]-4*(r['predict'][1]-r[a][1])
                 for r in (s['arms'] for s in data['starts'])]
            comparisons[a] = [sum(d),sum(sorted(d)[:-2]),sum(x>0 for x in d),sum(x<0 for x in d)]
    need(fr.wire(comparisons)==fr.wire(data['comparisons']))
    passed = all(min(gain,trim,pos-neg)>0 for a,(gain,trim,pos,neg) in comparisons.items()
                 if a!='advance')
    need(data['passed'] is passed)
    return dict(passed=passed,net_2_4_8=totals,comparisons=comparisons,
                paid=sum(c['paid'] for c in groups.values()),delayed=sum(c['left'] for c in groups.values()))


def main():
    root = Path(__file__).parent
    fr.check_models(fr.bound((root/'models.json').read_bytes(),fr.MODELS))
    obj = fr.bound((root/'weights.json').read_bytes(),WEIGHTS)
    data = fr.bound((root/'reallocate11fy.json').read_bytes(),REPORT)
    expected = regress()
    errors = heads(obj,expected)
    result = verify(data)
    probes = [(('forecast',),'0'*64),(('schema',),'vw-fr-1'),(('published',),False),
              (('passed',),True),(('fields',0),'wrong'),(('starts',0,'seed'),528),
              (('starts',0,'arms','advance',11),2),(('starts',0,'arms','list',12),1),
              (('starts',0,'arms','predict',7),95),(('starts',0,'arms','prior',11),0),
              (('profiles','abrupt','rotate',12),0),(('comparisons','latest',1),0),
              (('comparisons','advance',0),0)]
    probes.extend((('starts',0,'events',0,i),x) for i,x in enumerate(('stable',6,11,2,5)))
    count = fr.mutations(verify,data,probes)
    altered = json.loads(obj['heads'][0])
    altered['weights'][1] += .000001
    count += fr.mutations(lambda x:heads(x,expected),obj,[
        (('heads',0),fr.wire(altered).decode()),(('heads',1),obj['heads'][0]),
        (('schema',),'vw-fr-1')])
    result.update(mutations=count,training_rows=77824,max_weight_errors=errors)
    print(fr.wire(result).decode())


if __name__=='__main__':
    main()
