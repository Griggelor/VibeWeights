"""Recompute the fully crossed trial from inputs and the JA calibration."""
from hashlib import sha256
from io import BytesIO
from math import sumprod
from pathlib import Path
import json
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'source11is'
v = runpy.run_path(str(OLD/'verify_ja.py'))
pairs, normal, rnd, wire, digest, ridge = (v[k] for k in ('pairs','normal','rnd','wire','digest','ridge'))
ARMS = 'learn learn_plus mean mean_plus flip flip_plus empirical empirical_plus masked masked_plus local'.split()
FIT = 'a046ba912e5aed705e0a89ed54d7e2eea1fdeb1b3a61798aa484ab95c9fe68d5'


def frozen():
    content = (OLD/'ja.json').read_bytes()
    if sha256(content).hexdigest() != FIT:
        raise ValueError('bad source model')
    return json.loads(content)['beta']


def images(path, lo, hi):
    if path is None:
        return v['read'](None)
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != '3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92':
        raise ValueError('invalid digit archive')
    with np.load(BytesIO(raw), allow_pickle=False) as data:
        x,y,test,gold = [data[k].astype(np.int64) for k in ('trainx','trainy','t10kx','t10ky')]
    used = [0]*10
    ids = []
    for i, k in enumerate(gold):
        if lo <= used[k] < hi:
            ids.append(i)
        used[k] += 1
    if len(ids) != 10*(hi-lo):
        raise ValueError('missing digit')
    return x.reshape(-1,196), y, test[ids].reshape(-1,196), gold[ids]


def assess(designs, beta):
    return [min(1000,max(-1000,rnd(sumprod(row, beta),10**6))) for row in designs]


def blend(local, rows, amounts):
    all_rows = [normal(local)] + list(map(normal, rows))
    return tuple(sumprod(amounts, c) for c in zip(*all_rows,strict=True))


def alternatives(own, sources, examples, beta):
    full = list(v['describe'](own,sources,examples))
    stripped = list(v['describe']((0,)*len(own), sources, examples))
    ratios = (assess(full,beta), [1000,1000], [1000 if r[1]>=0 else -1000 for r in full],
              [10*r[1] for r in full], assess(stripped,beta))
    return [blend(own,sources,[k,*ratio]) for ratio in ratios for k in (0,1000)] + [blend(own,[],[1000])]


def report(models, origins, exam, truth, broken, rare=None):
    decisions = []
    for point, group in zip(origins,models,strict=True):
        x = 6*exam-point
        if int(abs(x).max()) * max(sum(map(abs,row)) for row in group) >= 2**63:
            raise ValueError('overflow risk')
        decisions.append(x @ np.array(group,dtype=np.int64).T < 0)
    a, b = np.array(pairs).T
    marks = []
    weights = list(zip(*models, strict=True))
    for k, votes in enumerate(np.array(decisions).transpose(2,1,0)):
        won = np.where(votes,b,a)
        count = np.array([(won==z).sum(axis=1) for z in range(10)])
        match = count.max(axis=0) == count
        low = match.argmax(axis=0) == truth
        high = 9-match[::-1].argmax(axis=0) == truth
        if k == 0:
            previous = low
        marks.append([*v['tally'](votes,truth,broken),int(high.sum()),int((previous & ~low).sum()),
                      int((low & ~previous).sum()),sum(set(row)=={0} for row in weights[k]),
                      int((low & (truth==rare)).sum()) if rare is not None else None])
    return digest(weights),marks


def reconstruct(seed,data,beta):
    x,y,exam,gold = data
    partition = v['partition'](seed,y)
    records = v['prepare'](seed,x,partition)
    origins = [row[0] for row in records]
    choices = [[alternatives(own, v['donors'](records,seed,j,k)[1], first+paid,beta) for k in range(3)]
               for j,(_,first,paid,_,_,own,_) in enumerate(records)]
    for mode in range(4):
        faults = [v['fault'](seed,j,mode) for j in range(45)]
        groups = [w[f] for w,f in zip(choices,faults,strict=True)]
        yield [seed,mode,digest(partition),*report(groups,origins,exam,gold,{j for j,f in enumerate(faults) if f})]


def check(raw,path=None):
    beta = frozen()
    data = json.loads(raw)
    panels = [[27552,0,0]] if path is None else [[27552,300,400],[27560,400,500]]
    expected = dict(schema='vw-judge-1',published=0,arms=ARMS,panels=panels,fit=FIT,
                    dataset='uci' if path is None else 'mnist',size=697 if path is None else 1000,rows=[])
    if (type(data) is not dict or type(data.get('rows')) is not list
            or len(data['rows']) != 32*len(panels) or wire({**data,'rows':[]}) != wire(expected)):
        raise ValueError('invalid JC manifest')
    for start,lo,hi in panels:
        digits = images(path,lo,hi)
        for seed in range(start,start+8):
            for row in reconstruct(seed,digits,beta):
                if wire(data['rows'][len(expected['rows'])]) != wire(row):
                    raise ValueError(f'JC mismatch at {seed}, {row[1]}')
                expected['rows'].append(row)
    if raw != wire(expected)+b'\n':
        raise ValueError('noncanonical JC')
    print('JC OK',expected['dataset'],len(expected['rows']),'schools x conditions')


if __name__ == '__main__':
    if len(sys.argv)>3:
        raise SystemExit('usage: verify_jc.py [record [digits.npz]]')
    check((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'jc.json').read_bytes(),
          sys.argv[2] if len(sys.argv)>2 else None)
