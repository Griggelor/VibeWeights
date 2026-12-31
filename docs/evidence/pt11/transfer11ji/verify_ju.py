"""Reconstruct retained cross-corpus requests from the five pinned source files."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
js = runpy.run_path(str(HERE/'verify_js.py'))
jo = js['jo']


def separate(groups,offset):
    first,train,test = {},[],[]
    for name,batches in groups:
        for i,batch in enumerate(batches):
            accepted = []
            for pos,row in enumerate(batch):
                key = sha256(row.tobytes()).digest()
                if key in first:
                    continue
                first[key] = name
                if name=='train':
                    accepted.append(pos)
                elif name=='test' and pos>=offset:
                    test.append((key,i,row))
            if name=='train':
                train.append(batch[accepted])
    return first,train,test


def both(path):
    raw = jo['corpus'](path)
    left = separate(((name,[block for area in raw[name].values() for block in area])
                     for name in ('train','val','test')),24)
    del raw
    right = separate(zip(('train','test'),js['corpus'](path),strict=True),32)
    return left,right


def filtered(data,exclude):
    _,train,rows = data
    labels,exam = zip(*[(i,x) for key,i,x in rows if key not in exclude],strict=True)
    return train,np.stack(exam),np.asarray(labels,np.int64)


def prepared(path):
    left,right = both(path)
    shared = set(left[0]).intersection(right[0])
    overlap = {k for k in shared if left[0][k]==right[0][k]=='train'}
    if len(shared)!=17 or len(overlap)!=8:
        raise ValueError('different cross-corpus overlap')
    sets = {}
    for key,data,n in (('clinc',left,865),('bank',right,550)):
        train,exam,gold = filtered(data,shared)
        train = [batch[[sha256(x.tobytes()).digest() not in overlap for x in batch]]
                 for batch in train]
        if len(exam)!=n or min(map(len,train))<32:
            raise ValueError('insufficient distinct material')
        sets[key] = train,exam,gold
    return sets


def calibrate(first,second):
    similarity = jo['products'](first,second)
    n = len(similarity)
    pairs = similarity.diagonal().tolist()*2
    hardest = []
    for side in (similarity,similarity.T):
        for i,row in enumerate(side.tolist()):
            hardest.append(max(row[:i]+row[i+1:]))
    values = set(pairs+hardest)
    def quality(t):
        correct = sum(x>t for x in pairs)+sum(x<=t for x in hardest)
        return correct,t
    return max(quality(t) for t in values | {min(values)-1})[1]


def draw(seed,name,blocks):
    ids = [Random(f'ju-{name}-{seed}-{i}').sample(range(len(block)),32)
           for i,block in enumerate(blocks)]
    stack = np.stack([block[rows] for block,rows in zip(blocks,ids,strict=True)])
    def fit(a,b):
        return jo['normalize'](jo['ridge'](stack[:,a:b]))
    local = fit(20,32)
    boundary = calibrate(fit(20,26),fit(26,32))
    return ids,local,(fit(0,10),fit(10,20)),boundary


def incoming(seed,name,k,mode,donor,alien):
    rng = Random(f'ju-map-{name}-{seed}-{k}')
    n,m = len(donor),len(alien)
    order = rng.sample(range(n),n)
    distant = rng.sample(range(m),m)
    start = n-{'all':0,'half':n//2,'alien':n}[mode]
    mapping = order[:start]+[-1]*(n-start)
    rows = np.zeros_like(donor)
    rows[:start] = donor[order[:start]]
    length = min(m,n-start)
    rows[start:start+length] = alien[distant[:length]]
    return mapping,rows


def links(own,received,correct,t):
    scores = jo['products'](own,received)
    active = received.any(axis=1)
    permutation = js['optimum'](scores)
    full = [slot if active[slot] else -1 for slot in permutation]
    reverse = {label:pos for pos,label in enumerate(correct) if label>=0}
    oracle = [reverse.get(i,-1) for i in range(len(own))]
    mutual = []
    for i,values in enumerate(scores):
        j = int(np.argmax(values))
        same = (active[j] and np.count_nonzero(values>=values[j])==1
                and np.count_nonzero(scores[:,j]>=values[j])==1)
        mutual.append(j if same else -1)
    def clipped(p,threshold):
        return [j if active[j] and int(scores[i,j])>threshold else -1 for i,j in enumerate(p)]
    choices = dict(full=full,mutual=mutual,oracle=oracle,late=clipped(permutation,t))
    for model,limit in (('learned',t),('zero',0),('tenth',107374182),('fifth',214748364)):
        benefits = np.maximum(0,scores-limit)
        choices[model] = clipped(js['optimum'](benefits),limit)
    return choices


def combine(own,banks,maps):
    active = np.zeros(len(own),dtype=bool)
    total = own.copy()
    for rows,slots in zip(banks,maps,strict=True):
        ids = [i for i in slots if i>=0]
        if len(set(ids))!=len(ids) or not all(rows[j].any() for j in ids):
            raise ValueError('empty or repeated contribution')
        total += jo['select'](rows,slots)
        active |= np.array(slots)>=0
    head = total.copy()
    if active.any():
        head[active] = jo['normalize'](total[active])
    return head,total


def school(seed,name,sets,fitted):
    _,exam,gold = sets[name]
    ids,own,donors,t = fitted[name]
    foreign = fitted['bank' if name=='clinc' else 'clinc'][2]
    base = jo['products'](exam,own).argmax(axis=1)==gold

    def mark(rows):
        scores = jo['products'](exam,rows)
        predictions = scores.argmax(axis=1)
        hits = predictions==gold
        tied = np.count_nonzero(scores==scores.max(axis=1,keepdims=True),axis=1)>1
        return dict(hits=int(hits.sum()),ties=int(tied.sum()),gain=int((hits & ~base).sum()),
                    loss=int((base & ~hits).sum()),answers=jo['digest'](predictions),
                    weights=jo['digest'](rows))

    local = mark(own)
    cases = {}
    for mode in ('all','half','alien'):
        layout,banks = zip(*(incoming(seed,name,j,mode,donors[j],foreign[j]) for j in (0,1)),
                           strict=True)
        choices = [links(own,rows,truth,t) for rows,truth in zip(banks,layout,strict=True)]
        assign = {k:[d[k] for d in choices] for k in choices[0]}
        scores = {'own':local}
        for key,pair in assign.items():
            head,raw = combine(own,banks,pair)
            scores[key] = mark(head)
            if key=='full':
                scores['js'] = mark(raw)
        single = combine(own,banks[1:],assign['learned'][1:])[0]
        cases[mode] = dict(assign=assign,scores=scores,single=mark(single),none=local)
    return dict(seed=seed,dataset=name,size=len(exam),threshold=t,
                split=sha256(jo['wire'](ids)).hexdigest(),cases=cases)


def expected(sets):
    for seed in range(27844,27848):
        fitted = {name:draw(seed,name,data[0]) for name,data in sets.items()}
        for name in ('clinc','bank'):
            yield school(seed,name,sets,fitted)


def verify(raw,schools):
    data = json.loads(raw)
    files = {**js['FILES'],'data_full.json':jo['RAW'],'domains.json':jo['DOMAINS']}
    result = dict(schema='vw-partial-1',published=0,files=files,schools=[])
    if (type(data) is not dict or type(data.get('schools')) is not list
            or len(data['schools'])!=8 or jo['wire']({**data,'schools':[]})!=jo['wire'](result)):
        raise ValueError('wrong cross-corpus manifest')
    for observed,item in zip(data['schools'],schools,strict=True):
        if jo['wire'](observed)!=jo['wire'](item):
            raise ValueError(f"wrong JU assignment or outcome at {item['dataset']} {item['seed']}")
        result['schools'].append(item)
    if jo['wire'](result)+b'\n'!=raw:
        raise ValueError('noncanonical JU archive')


def check(raw,path):
    verify(raw,expected(prepared(path)))
    print('JU verified 8 schools, 24 paired layouts')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: verify_ju.py record input_directory')
    check(Path(sys.argv[1]).read_bytes(),sys.argv[2])
