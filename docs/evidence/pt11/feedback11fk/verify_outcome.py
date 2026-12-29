"""Reconcile the FK observation schedule and recompute scores without model code."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from re import fullmatch

HERE = Path(__file__).resolve().parent
ARMS = ('fk','split','matched','capped','joint','ff2','fe')
SEEDS = range(416,448)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(s):
    return type(s) is str and fullmatch('[a-f0-9]{64}',s)


def nat(x):
    return type(x) is int and x>=0


def packed(weights):
    obj = dict(weights=weights,schema='vw-fk-1')
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def calibration(data):
    raw = (HERE.parent/'allocation11ff/strategy11ff2.json').read_bytes()
    require(sha256(raw).hexdigest()=='c8688173ba5f975666f1ab452158f54a5d85b4fe4248dc90793573788c397d81','prior')
    prior = json.loads(raw)
    require(all(prior[k]==data[k] for k in ('base','initiative'))
            and data['ff2_units']==prior['paired_units']==3028,'calibration')
    restart, = data['restarts']
    require(restart[:2]==[24,32] and restart[2]>data['checkpoint_bytes']>data['head_bytes']
            and digest(restart[3]),'restart')
    head = packed(data['weights'])
    require(len(data['weights'])==3 and all(len(w)==16 for w in data['weights'])
            and data['head_bytes']==len(head) and sha256(head).hexdigest()==data['head'],'head')
    require(len(data['training'])==48,'training starts')
    zero = sha256(packed([[0.]*16]*3)).hexdigest()
    draw,inspect = Random(404368),Random(811368)
    counts,seen = Counter(),set()
    for i,block in enumerate(data['training']):
        require(block['seed']==368+i and block['changed'] is (i>=32)
                and len(block['entries'])==16 and digest(block['before'])
                and (i>=2 or block['before']==zero),'start')
        for coin,plan,prob,n,paid,missing,own,proof,key,rows in block['entries']:
            require(nat(coin) and coin==draw.randrange(8) and plan in ('split','matched')
                    and (coin>=2 or plan==('split','matched')[coin])
                    and (prob==7 or (coin<2 and prob==1)) and type(prob) is int
                    and (n and i>=2 or prob==(7 if plan=='split' else 1)),'draw')
            require(digest(proof) and digest(key) and key not in seen,'binding')
            seen.add(key)
            require(all(nat(x) for x in (n,paid,missing,own)) and max(missing,own)<=paid<=6,'charges')
            counts.update({'positions':n,'paid':paid,'missing':missing,'own':own,plan:1,
                           'same':int(n==0),'rare_choice':int(prob==1),'explore':int(coin<2)})
            lost = inspect.randrange(8)==0
            require((rows is None)==lost,'packet')
            if lost:
                counts['lost'] += 1
                continue
            require(len(rows)==sum(inspect.randrange(2)==0 for _ in range(n)),'sample')
            last = -1
            for slot,action,uses,correct in rows:
                require(nat(slot) and slot>last and action in ('hold','keep','check','teach')
                        and nat(uses) and uses<=640,'slot')
                last = slot
                require(correct is None and (not uses or action!='keep')
                        or type(correct) is bool and uses and action!='hold','outcome')
                counts.update({'samples':1,action:1,'zero':int(not uses),'contacts':int(correct is not None)})
    return counts


def verify(data):
    require(data['schema']=='vw-fk-study-1' and type(data['published']) is int
            and data['published']==0,'scope')
    counts = calibration(data)
    rows = data['rows']
    grid = product(SEEDS,('stable','swap','recover','collapse'),('routine','fault','kin','shift'))
    require([(r['seed'],r['group'],r['profile']) for r in rows]==list(grid),'grid')
    totals = {a:[0]*13 for a in ARMS}
    values = {a:[[0,0] for _ in SEEDS] for a in ARMS}
    for r in rows:
        scores = r['scores']
        chosen,prior = r['choices']
        counts['exam_'+chosen] += 1
        require(set(scores)==set(ARMS) and digest(r['proof']) and chosen in ('split','matched')
                and prior in ('joint','split') and scores['fk']==scores[chosen]
                and scores['ff2']==scores[prior],'frozen choices')
        require(scores['split'][0]==scores['matched'][0]>=scores['capped'][0],'equal spend')
        cheaper = scores['split'][0]>scores['capped'][0]
        require(scores['matched']==scores['split' if cheaper else 'capped']
                and cheaper==((r['seed'],r['group'],r['profile'])==(425,'collapse','kin')),'fallback')
        for arm,v in scores.items():
            require(len(v)==13 and all(nat(x) for x in v) and max(v[1:3])<=v[0]<=6,'cost')
            for j in (0,1):
                right,wrong = v[3+2*j:5+2*j]
                a,b,c = v[7+3*j:10+3*j]
                require(right+wrong<=640 and a<=right and b<=wrong and c<=640-right-wrong
                        and a+b+c==sum(scores['split'][7+3*j:10+3*j]),'applications')
                values[arm][r['seed']-416][j] += right-4*wrong
            totals[arm] = [x+y for x,y in zip(totals[arm],v)]
    report = {}
    for j in (0,1):
        for arm in ARMS:
            d = [x[j]-y[j] for x,y in zip(values['fk'],values[arm])]
            wins = [sum(x>0 for x in d),d.count(0),sum(x<0 for x in d)]
            mean = sum(x[j] for x in values[arm])/len(rows)
            if j==0:
                require(mean==data['means'][arm] and (arm=='fk' or wins==data['wins'][arm]),'summary')
            report[arm,j] = (mean,wins,sum(d),sum(sorted(d)[:-2]))
    passed = all(report[a,0][2]>0 and report[a,0][1][0]>report[a,0][1][2] for a in ('split','matched'))
    require(data['passed'] is passed,'decision')
    return counts,totals,report


def faults(data):
    verify(data)
    e = ('training',0,'entries',0)
    mutations = [('published',1),('weights',0,0,123.),('restarts',0,1,31),('training',1,'before','1'*64),
                 ('training',32,'changed',False),e+(0,1),e+(1,'matched'),e+(2,1),e+(4,7),
                 e+(8,data['training'][0]['entries'][1][8]),e+(9,None),e+(9,[]),e+(9,0,3,1),
                 ('rows',0,'profile','fault'),('rows',0,'scores','fk',3,300),
                 ('rows',0,'scores','matched',0,5),('rows',0,'scores','joint',9,0),
                 ('means','fe',-1),('wins','joint',[32,0,0]),('passed',True)]
    for *path,value in mutations:
        copy = deepcopy(data)
        x = copy
        for k in path[:-1]:
            x = x[k]
        x[path[-1]] = value
        try:
            verify(copy)
        except ValueError:
            continue
        raise ArithmeticError(path)
    return len(mutations)


if __name__=='__main__':
    data = json.loads((HERE/'outcome11fk.json').read_bytes())
    counts,totals,report = verify(data)
    print(counts)
    for a in ARMS:
        print(a,totals[a],report[a,0],report[a,1])
    print(faults(data),'detected')
