"""Reconstruct the Banking77 panel in file order using the independent JO encoder."""
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from random import Random
import re
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
jo = runpy.run_path(str(HERE/'verify_jo.py'))
FILES = {'train.csv':'b06e26ac675513959a63135f11b94ea7786ed02da65db93a5650d8838cbc664b',
         'test.csv':'d12d6e3bc4c3103966ae786dc435913c0c563dfa328f5a3646d0e62cfeeb474d',
         'categories.json':'53261da888122daf2d120d925458631d9619e15d82e56052e7a42e535ce32b63'}


def corpus(path):
    def read(name):
        raw = (Path(path)/name).read_bytes()
        if sha256(raw).hexdigest()!=FILES[name]:
            raise ValueError('different Banking77 archive')
        return raw.decode('utf-8')
    labels = json.loads(read('categories.json'))
    seen = set()
    def parse(name):
        content = csv.reader(StringIO(read(name),newline=''))
        if next(content)!=['text','category']:
            raise ValueError('unexpected corpus columns')
        records = {key:[] for key in labels}
        for text,category in content:
            terms = re.findall('[a-z0-9]+',text.lower())
            if not terms:
                continue
            row = jo['encode'](terms)
            key = sha256(row.tobytes()).digest()
            if key not in seen:
                records[category].append(row)
                seen.add(key)
        return tuple(np.stack(records[key]) for key in labels)
    return parse('train.csv'),parse('test.csv')


def optimum(matrix):
    """Primal-dual assignment via alternating trees. Verify both integer objectives."""
    if (type(matrix) is not np.ndarray or matrix.ndim!=2 or matrix.shape[0]!=matrix.shape[1]
            or matrix.dtype.kind!='i' or not len(matrix)):
        raise ValueError('bad assignment problem')
    a = matrix.tolist()
    n = len(a)
    u,v = list(map(max,a)),[0]*n
    row,col = [-1]*n,[-1]*n
    for root in range(n):
        active,used = {root},set()
        links = [root]*n
        costs = [u[root]+v[j]-a[root][j] for j in range(n)]
        while True:
            delta,slot = min((costs[j],j) for j in range(n) if j not in used)
            for i in active:
                u[i] -= delta
            for j in range(n):
                if j in used:
                    v[j] += delta
                else:
                    costs[j] -= delta
            used.add(slot)
            i = col[slot]
            if i<0:
                while slot>=0:
                    i = links[slot]
                    col[slot],row[i],slot = i,slot,row[i]
                break
            active.add(i)
            for j in range(n):
                gap = u[i]+v[j]-a[i][j]
                if j not in used and gap<costs[j]:
                    costs[j],links[j] = gap,i
    if (sorted(row)!=list(range(n)) or any(u[i]+v[j]<a[i][j] for i in range(n) for j in range(n))
            or sum(u)+sum(v)!=sum(a[i][j] for i,j in enumerate(row))):
        raise ValueError('unproven assignment optimum')
    return row


def rotations(seed,source,count):
    order = Random(f'js-order-{seed}-{source}').sample(range(77),count)
    ids = list(range(77))
    for j,k in zip(order,order[1:]+order[:1],strict=True):
        ids[j] = k
    return ids


def score(rows,exam):
    logits = jo['products'](exam,rows)
    answers = logits.argmax(axis=1)
    maximum = logits.max(axis=1,keepdims=True)
    ties = np.count_nonzero(logits==maximum,axis=1)>1
    return dict(hits=int((answers==np.arange(len(exam))//16).sum()),total=len(exam),
                ties=int(ties.sum()),answers=jo['digest'](answers),weights=jo['digest'](rows))


def panel(local,donors,center,puppils,prior):
    links = []
    for source,proto in zip(donors,puppils,strict=True):
        rows = jo['align'](local,source)
        links.append(dict(mutual=rows['mutual'],greedy=rows['greedy'],
                          optimal=optimum(jo['products'](local,source)),
                          center=optimum(jo['products'](center,proto)),
                          jo=jo['align'](center,proto)['mutual']))
    result = {k:[assignment[k] for assignment in links] for k in links[0]}
    result['stable'] = result['optimal'] if prior is None else prior
    return result


def school(data,seed):
    blocks,test = data
    normalize = jo['normalize']
    ids = [Random(f'js-{seed}-{k}').sample(range(len(block)),32) for k,block in enumerate(blocks)]
    stack = np.stack([block[order] for block,order in zip(blocks,ids,strict=True)])
    exam = np.concatenate([r[:16] for r in test])
    lessons = stack[:,24:].reshape(-1,stack.shape[-1])
    ridge = jo['ridge']
    sources = [normalize(ridge(stack[:,k:k+10])) for k in (0,10)]
    centers = [normalize(stack[:,k:k+10].sum(axis=1)) for k in (0,10)]
    cases = []
    results = {}
    for stop in (24,32):
        raw = ridge(stack[:,20:stop])
        local = normalize(raw)
        center = normalize(stack[:,20:stop].sum(axis=1))
        heads = dict(own=local,raw=raw,central=ridge(stack[:,:stop]),
                     prototype=center,oracle=local+sum(sources))
        results[stop] = local,center,{k:score(w,exam) for k,w in heads.items()}
    for shift in (0,38,77):
        layout = [rotations(seed,j,shift) for j in (0,1)]
        reported = [sources[i][q] for i,q in enumerate(layout)]
        offered = [centers[i][q] for i,q in enumerate(layout)]
        stages = []
        for stop in (24,32):
            own,center,base = results[stop]
            prior = stages[0]['assign']['optimal'] if stages else None
            assign = panel(own,reported,center,offered,prior)
            scores = {**base,'declared':score(own+sum(reported),exam)}
            for way,maps in assign.items():
                rows = offered if way=='jo' else reported
                left,right = [jo['select'](w,q) for w,q in zip(rows,maps,strict=True)]
                head = normalize(center+left+right) if way=='jo' else own+left+right
                scores[way] = score(head,exam)
                if way=='optimal':
                    scores['external'] = score(left+right,exam)
                    if stop==24:
                        receipt = jo['digest'](jo['products'](lessons,head).argmax(axis=1))
                    else:
                        single,other = score(own+right,exam),score(own+left,exam)
            stages.append(dict(scores=scores,assign=assign))
        cases.append(dict(shift=shift,map=sha256(jo['wire'](layout)).hexdigest(),
                          before=stages[0],after=stages[1],lessons=receipt,
                          single=single,other=other,none=base['own']))
    return dict(seed=seed,split=sha256(jo['wire'](ids)).hexdigest(),cases=cases)


def verify(raw,rebuild):
    data = json.loads(raw)
    expected = dict(schema='vw-banking-1',published=0,files=FILES,schools=[])
    if (type(data) is not dict or type(data.get('schools')) is not list
            or len(data['schools'])!=4 or jo['wire']({**data,'schools':[]})!=jo['wire'](expected)):
        raise ValueError('different Banking77 archive')
    for seed,record in enumerate(data['schools'],27840):
        item = rebuild(seed)
        if jo['wire'](record)!=jo['wire'](item):
            raise ValueError(f'wrong Banking77 assignment, weights or outcome at school {seed}')
        expected['schools'].append(item)
    if jo['wire'](expected)+b'\n'!=raw:
        raise ValueError('noncanonical Banking77 measurement')


def check(raw,path):
    data = corpus(path)
    if tuple(sum(map(len,split)) for split in data)!=(9939,3016):
        raise ValueError('incomplete Banking77 split')
    verify(raw,lambda seed: school(data,seed))
    print('JS verified 4 schools, 12 paired layouts')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: verify_js.py record input_directory')
    check(Path(sys.argv[1]).read_bytes(),sys.argv[2])
