"""Independently replay M3 and M3b scoring and refit the private numeric head."""
import hashlib
import json
from pathlib import Path
from random import Random
import sys
from fractions import Fraction
from vibeweights import carry12 as c

HERE = Path(__file__).resolve().parent


def read(name):
    events = json.loads((HERE/name).read_bytes())
    def event(tag):
        row, = [v for v in events if v['event']==tag]
        return row
    if event('download')['sha256']!=json.loads((HERE.parent/'reason'/'instruct.json').read_bytes())['sha256']:
        raise ValueError('wrong teacher')
    test = event('start')['test']
    hidden = set(test)
    if len(hidden)!=30 or hidden!={i%10*10+i//10 for i in hidden}:
        raise ValueError('invalid split')
    rnd = Random(374)
    chains = []
    for _ in range(128):
        chain = []
        prev = 0
        for _ in range(8):
            i = rnd.choice([k for k in test if k%10>=prev])
            prev = int(i%10+i//10>9)
            chain.append(i)
        chains.append(chain)
    methods = {}
    observations = {}
    for entry in events:
        if entry['event']=='selection':
            ids, labels = entry['ids'],entry['labels']
            if len(set(ids))!=32 or len(ids)!=32 or set(ids)&hidden:
                raise ValueError('leakage')
            methods[entry['method']] = (ids,labels)
            for i,y in zip(ids,labels,strict=True):
                if entry['method']!='direct' and observations.setdefault(i,y)!=y:
                    raise ValueError('changed label')
    full = {v['i']:int(v['response']) for v in events if v['event']=='whole'}
    if full and {i:int(v>=10) for i,v in full.items()}!=observations:
        raise ValueError('invalid conversion')
    if len(observations)!=event('teacher')['distinct'] or sum(
            y==int(i%10+i//10>=10) for i,y in observations.items())!=event('teacher')['correct']:
        raise ValueError('invalid host score')
    digests = {}
    for v in events:
        if v['event']!='test':
            continue
        digests[v['key']] = {k:v['bits'][k] for k in ('one','oneBypass','two','twoBypass')}
        for path, bits in v['bits'].items():
            matches = {i: int(bit)==int(i%10+i//10>=10) for i,bit in zip(test,bits,strict=True)}
            if [sum(matches.values()),sum(all(matches[k] for k in chain) for chain in chains)]!=v['hits'][path]:
                raise ValueError('score disagreement')
    digest = hashlib.sha256(json.dumps(digests,sort_keys=True).encode()).hexdigest()
    if (len(digests)!=30 or digest!=event('restart')['digest'] or digest!=event('verified')['digest']):
        raise ValueError('restart mismatch')
    return methods, observations, test, digests, events


def fit(ids,labels):
    # Refit via the two-dimensional primal ridge equations, independent of the dual implementation.
    x = [i//10 for i in ids]
    y = [i%10 for i in ids]
    z = [2*v-1 for v in labels]
    n = len(ids)
    def cross(a,b):
        return n*sum(i*j for i,j in zip(a,b,strict=True))-sum(a)*sum(b)
    penalty = Fraction(cross(x,x)+cross(y,y),100*n)
    a, b, d = cross(x,x)+penalty, cross(x,y), cross(y,y)+penalty
    det = a*d-b*b
    left = (d*cross(x,z)-b*cross(y,z))/det
    right = (a*cross(y,z)-b*cross(x,z))/det
    bias = (sum(z)-left*sum(x)-right*sum(y))/n
    return left,right,bias


def exact_score(w):
    return sum((w[0]*a+w[1]*(b+i)+w[2]>0)==(a+b+i>9)
               for a in range(10) for b in range(10) for i in (0,1))


def score(w):
    return sum(c.predict(w,a,b,i)==int(a+b+i>9) for a in range(10)
               for b in range(10) for i in (0,1))


def run():
    read('blocks.json')
    methods, observed, test, _, events = read('blocks_sum.json')
    outputs = {v['key']:v['bits']['digits'] for v in events if v['event']=='test'}
    saved = None
    for name,(ids,labels) in methods.items():
        scores = []
        for n in (2,4,8,16,32):
            w = fit(ids[:n],labels[:n])
            tie_errors = []
            for i,bit in zip(test,outputs[name+str(n)],strict=True):
                value = w[0]*(i//10)+w[1]*(i%10)+w[2]
                if int(value>0)!=int(bit):
                    if value!=0 or n!=2:
                        raise ValueError('numeric baseline diverged away from tie')
                    tie_errors.append(i)
            if tie_errors:
                print(name,n,'ties with changed bit',tie_errors)
            scores.append(exact_score(w))
        print(name,scores)
        if name=='active':
            saved = c.compact(list(map(float,w)))
            for a in range(10):
                for b in range(10):
                    for i in (0,1):
                        if (w[0]*a+w[1]*(b+i)+w[2]>0)!=c.predict(saved,a,b,i):
                            raise ValueError('compression changed function')
    # Fixed endpoints, then smallest absolute margin. No hidden labels.
    pool = sorted(observed)
    ids = [0,99]
    for n in range(2,33):
        w = fit(ids,[observed[i] for i in ids])
        if n in (2,4,8,16,32):
            print('margin',n,exact_score(w))
        if n<32:
            ids.append(min((i for i in pool if i not in ids),
                           key=lambda i:abs(w[0]*(i//10)+w[1]*(i%10)+w[2])))
    if score(saved)!=200 or not all(type(v) is int for v in saved):
        raise ValueError('standalone transfer failed')
    print('compact',saved)
    return saved


if __name__=='__main__':
    run()
