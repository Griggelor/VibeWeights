"""Independent reconstruction of the CLINC transfer experiment. No learner imports."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import sys
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
RAW = '36923c3705a59e08fe9c3883d8bc2dd966ef93e22cb78ac41171782a698d56e0'
DOMAINS = 'b947b579d3b8e74b06f93b01083d8efaff2888b43a3e362533bd88a6e1211b3a'
SPLITS = ('train','val','test')


def load(path):
    def read(name,expected):
        data = (Path(path)/name).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ValueError('unexpected CLINC source')
        return json.loads(data)
    return read('data_full.json',RAW),read('domains.json',DOMAINS)


def encode(tokens):
    counts = Counter()
    for word in tokens:
        counts['w:'+word] += 4
        padded = '^'+word+'$'
        counts.update('c:'+padded[k:k+3] for k in range(len(word)))
    row = np.zeros(2048,dtype=np.int64)
    for key,count in counts.items():
        row[zlib.crc32(key.encode('ascii')) & 2047] += count
    if not counts:
        raise ValueError('empty request')
    return np.rint(row*1024 / np.sqrt(row@row)).astype(np.int64)


def corpus(path):
    raw,topics = load(path)
    seen, groups = set(),{}
    for split,size in zip(SPLITS,(14972,2984,4477),strict=True):
        records = {label:[] for labels in topics.values() for label in labels}
        for text,label in raw[split]:
            key = tuple(re.findall('[a-z0-9]+',text.lower()))
            if key and key not in seen:
                seen.add(key)
                records[label].append(encode(key))
        if sum(map(len,records.values()))!=size:
            raise ValueError('different usable requests')
        groups[split] = {topic:tuple(np.stack(records[label]) for label in labels)
                         for topic,labels in topics.items()}
    return groups


def outsiders(path):
    raw,_ = load(path)
    groups,seen = {},set()
    for split,size in zip(SPLITS,(100,100,1000),strict=True):
        rows = []
        for text,label in raw['oos_'+split]:
            key = tuple(re.findall('[a-z0-9]+',text.lower()))
            if key in seen or label!='oos':
                raise ValueError('duplicate or invalid outside request')
            seen.add(key)
            rows.append(encode(key))
        if len(rows)!=size:
            raise ValueError('different outside size')
        groups[split] = np.stack(rows)
    return groups


def normalize(rows):
    """Integer directions at length 32768, including empty rows."""
    norms = np.sqrt(np.einsum('ij,ij->i',rows,rows))
    return np.rint(rows*32768 / np.maximum(norms[:,None],1)).astype(np.int64)


def distinct(groups):
    # Preserve the test positions before filtering. No replacement from another experiment.
    seen,blocks,exam,labels = set(),[],[],[]
    for name in SPLITS:
        ordered = [a for topic in groups[name].values() for a in topic]
        for k,block in enumerate(ordered):
            accepted = []
            for j,row in enumerate(block):
                key = sha256(row.tobytes()).digest()
                if key in seen:
                    continue
                seen.add(key)
                if name == 'train':
                    accepted.append(j)
                if name == 'test' and j < 8:
                    exam.append(row)
                    labels.append(k)
            if name == 'train':
                blocks.append(block[accepted])
    return blocks,np.stack(exam),np.asarray(labels,dtype=np.int64)


def school_inputs(groups,seed):
    blocks,exam,labels = groups
    selected = [Random(f'jo-{seed}-{k}').sample(range(len(b)),88) for k,b in enumerate(blocks)]
    stack = np.stack([block[rows] for block,rows in zip(blocks,selected,strict=True)])
    return stack,exam,labels,selected


def rotations(seed,source,count):
    slots = list(range(150))
    for topic in range(10):
        swap = Random(f'jo-shift-{seed}-{source}-{topic}').sample(range(15*topic,15*topic+15),count)
        for before,after in zip(swap,swap[1:]+swap[:1],strict=True):
            slots[before] = after
    return slots


def products(left,right):
    # Every partial sum is exactly representable. Independent of BLAS summation order.
    def amplitude(matrix):
        return max(abs(int(matrix.min())),abs(int(matrix.max())))
    bound = amplitude(left)*amplitude(right)*left.shape[1]
    if bound >= 2**53:
        raise ValueError('inexact product')
    scores = (left.astype(np.float64) @ right.astype(np.float64).T).astype(np.int64)
    audit = slice(None,None,53)
    if not np.array_equal(scores[audit],np.einsum('ik,jk->ij',left[audit],right)):
        raise ValueError('inconsistent score arithmetic')
    return scores


def align(local,external):
    scores = products(local,external)
    n = len(scores)
    if scores.shape != (n,n):
        raise ValueError('unequal label sets')
    best = scores.argmax(axis=1).tolist()
    confirmed = {}
    for goal,slot in enumerate(best):
        value = scores[goal,slot]
        if (np.count_nonzero(scores[goal] >= value) == 1
                and np.count_nonzero(scores[:,slot] >= value) == 1):
            confirmed[goal] = slot
    occupied = set(confirmed.values())
    mutual = [confirmed.get(i,-1 if i in occupied else i) for i in range(n)]
    strict = [i if confirmed.get(i)==i else -1 for i in range(n)]
    greedy = [-1]*n
    assigned = set()
    for _,i,j in sorted((-int(scores[i,j]),i,j) for i in range(n) for j in range(n)):
        if j not in assigned and greedy[i] == -1:
            greedy[i] = j
            assigned.add(j)
            if len(assigned)==n:
                break
    return dict(mutual=mutual,strict=strict,greedy=greedy,best=best)


def ridge(examples):
    """Solve the regularized system in feature space, using per-class sums as RHS."""
    width = examples.shape[-1]
    x = examples.reshape(-1,width).astype(np.float64)
    gram = x.T@x
    gram.flat[::width+1] += np.sum(x*x)/len(x)
    estimates = np.linalg.solve(gram,examples.sum(axis=1).T)
    return np.rint(10**9*estimates.T).astype(np.int64)


def wire(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(values):
    if np.min(values)<-(2**31) or np.max(values)>=2**31:
        raise ValueError('overflow in exported rows')
    return sha256(values.astype('<i4').tobytes()).hexdigest()


def score(weights,exam,labels):
    logits = products(exam,weights)
    chosen = logits.argmax(axis=1)
    ties = np.count_nonzero(logits==logits.max(axis=1,keepdims=True),axis=1)>1
    correct = chosen == labels
    return dict(hits=int(correct.sum()), total=len(exam), ties=int(ties.sum()),
                topics=[int(correct[labels//15 == k].sum()) for k in range(10)],
                answers=digest(chosen),weights=digest(weights))


def select(rows,mapping):
    if len(mapping)!=len(rows) or any(type(i) is not int or i < -1 or i >= len(rows) for i in mapping):
        raise ValueError('invalid contributor slot')
    return np.vstack([rows,np.zeros_like(rows[0])])[mapping]


def school(groups,seed):
    stack,exam,labels,selected = school_inputs(groups,seed)
    clean = [stack[:,i:i+32].sum(axis=1) for i in (0,32)]
    donors = [normalize(q) for q in clean]
    inputs = stack[:,72:88].reshape(-1,2048)
    cases = []
    locals_by_size = {}
    for n in (8,24):
        examples = stack[:,64:64+n]
        summed = examples.sum(axis=1)
        own = normalize(summed)
        central = normalize(summed+clean[0]+clean[1])
        locals_by_size[n] = own, dict(own=score(own,exam,labels),central=score(central,exam,labels),
                                      ridge=score(ridge(examples),exam,labels))
    for shift in (0,7,15):
        layout = [rotations(seed,k,shift) for k in (0,1)]
        reported = [donors[j][ids] for j,ids in enumerate(layout)]
        stages = []
        for n in (8,24):
            own, local_scores = locals_by_size[n]
            links = [align(own,w) for w in reported]
            assignments = {k:[d[k] for d in links] for k in links[0]}
            assignments['stable'] = stages[0]['assign']['mutual'] if stages else assignments['mutual']
            both = reported[0]+reported[1]
            scores = {**local_scores,
                      'mean':score(normalize(own+both),exam,labels),
                      'external':score(normalize(both),exam,labels),
                      'size':score(normalize(n*own+32*both),exam,labels),
                      'first':score(normalize(own+reported[0]),exam,labels)}
            for method,maps in assignments.items():
                a,b = [select(weights,ids) for weights,ids in zip(reported,maps,strict=True)]
                head = normalize(own+a+b)
                scores[method] = score(head,exam,labels)
                if method=='mutual':
                    if n==8:
                        lessons = digest(products(inputs,head).argmax(axis=1))
                    else:
                        single = score(normalize(own+b),exam,labels)
            stages.append(dict(scores=scores,assign=assignments))
        cases.append(dict(shift=shift,map=sha256(wire(layout)).hexdigest(),before=stages[0],
                          after=stages[1],lessons=lessons,single=single,none=local_scores['own']))
    return dict(seed=seed,split=sha256(wire(selected)).hexdigest(),cases=cases)


def verify(raw,rebuild):
    data = json.loads(raw)
    expected = dict(schema='vw-intent-1',published=0,
                    files={'data_full.json':RAW,'domains.json':DOMAINS},schools=[])
    if (type(data) is not dict or type(data.get('schools')) is not list
            or len(data['schools'])!=4 or wire({**data,'schools':[]})!=wire(expected)):
        raise ValueError('wrong intent manifest')
    for seed,record in enumerate(data['schools'],27800):
        item = rebuild(seed)
        if wire(record)!=wire(item):
            raise ValueError(f'wrong intent assignment, weights or outcome at school {seed}')
        expected['schools'].append(item)
    if raw != wire(expected)+b'\n':
        raise ValueError('noncanonical intent record')


def check(raw,path):
    groups = distinct(corpus(path))
    blocks,exam,_ = groups
    if len(exam)!=1182 or sum(map(len,blocks))!=14859 or min(map(len,blocks))!=93:
        raise ValueError('unexpected distinct panel')
    verify(raw,lambda seed: school(groups,seed))
    print('JO verified 4 schools, 12 paired layouts')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: verify_jo.py record input_directory')
    check(Path(sys.argv[1]).read_bytes(),sys.argv[2])
