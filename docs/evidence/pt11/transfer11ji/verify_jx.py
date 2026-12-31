"""Reconstruct the last CLINC reserve and the two independent votes per offered row."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
jw = runpy.run_path(str(HERE/'verify_jw.py'))
ju,jo,js,wire = (jw[k] for k in ('ju','jo','js','wire'))


def key(row):
    return sha256(row.tobytes()).digest()


def prepared(path):
    clinc = jo['corpus'](path)
    bank = js['corpus'](path)
    outside = jo['outsiders'](path)
    batches = {name:[r for area in groups.values() for r in area] for name,groups in clinc.items()}
    owned,train,_ = ju['separate']([('train',batches['train'])],0)
    remote = {key(x) for rows in bank[0] for x in rows}
    shared = set(owned) & remote
    if len(shared)!=8:
        raise ValueError('different shared training material')
    def cleaned(data):
        return [rows[[key(x) not in shared for x in rows]] for rows in data]
    forbidden = set(owned) | remote
    for blocks in (batches['test'],[r[:16] for r in batches['val']],outside.values(),bank[1]):
        forbidden.update(key(x) for block in blocks for x in block)
    exam,labels = [],[]
    for task,block in enumerate(batches['val']):
        for x in block[16:]:
            mark = key(x)
            if mark not in forbidden:
                forbidden.add(mark)
                exam.append(x)
                labels.append(task)
    return cleaned(train),cleaned(bank[0]),np.stack(exam),np.asarray(labels,np.int64)


def votes(local,received,links):
    halves = [jo['products'](batch.sum(axis=1),received) for batch in np.split(local,2,axis=1)]
    def confirmed(scores,i,j,reciprocal):
        value = scores[i,j]
        return (value>0 and np.count_nonzero(scores[:,j]>=value)==1
                and (not reciprocal or np.count_nonzero(scores[i,:]>=value)==1))
    out = {}
    for way in ('joint','split','mutual'):
        tests = [sum(halves)] if way=='joint' else halves
        out[way] = [j if j>=0 and all(confirmed(m,i,j,way=='mutual') for m in tests) else -1
                    for i,j in enumerate(links)]
    return out


def draw(train,bank,seed):
    ids,own,donors,t,fp = jw['fit'](seed,'clinc',train)
    local = np.stack([block[rows[20:32]] for block,rows in zip(train,ids,strict=True)])
    chosen = [Random(f'ju-bank-{seed}-{k}').sample(range(len(block)),32)
              for k,block in enumerate(bank)]
    other = np.stack([x[pos[:20]] for x,pos in zip(bank,chosen,strict=True)])
    foreign = [jo['normalize'](jo['ridge'](x)) for x in np.split(other,2,axis=1)]
    return ids,own,donors,t,fp,local,foreign


def mappings(seed,mode,donors,foreign,own,t,fp,local):
    inventory = []
    per_source = []
    n = len(own)
    for k in (0,1):
        donor,oracle = jw['received'](seed,'clinc',k,'one' if mode=='solo' else mode,
                                      donors[k],foreign[k])
        if mode=='solo':
            donor[1:] = 0
        proposed = jw['assign'](own,donor,t)
        count = sum(j>=0 for j in proposed)
        empty = [-1]*n
        links = dict(learned=proposed,own=empty,oracle=oracle,**votes(local,donor,proposed))
        for way in ('quarter','adaptive'):
            yes = jw['veto'](way,count,n,int(donor.any(axis=1).sum()),fp)
            links[way] = proposed if yes else empty
        inventory.append(donor)
        per_source.append(links)
    return inventory,{way:[a[way] for a in per_source] for way in per_source[0]}


def school(seed,sets):
    train,bank,exam,gold = sets
    _,own,donors,t,fp,local,foreign = draw(train,bank,seed)
    baseline = jo['products'](exam,own).argmax(axis=1)==gold

    def mark(rows):
        if rows.shape!=(150,2048):
            raise ValueError('incomplete head')
        values = jo['products'](exam,rows)
        predictions = values.argmax(axis=1)
        hits = predictions==gold
        tied = np.count_nonzero(values==values.max(axis=1,keepdims=True),axis=1)>1
        return dict(hits=int(hits.sum()),ties=int(tied.sum()),gain=int((hits&~baseline).sum()),
                    loss=int((baseline&~hits).sum()),answers=jo['digest'](predictions),
                    weights=jo['digest'](rows))

    cases = {}
    for mode in ('all','half','tenth','one','alien','solo'):
        banks,links = mappings(seed,mode,donors,foreign,own,t,fp,local)
        truth = links['oracle']
        possible = sum(j>=0 for row in truth for j in row)
        scores = {}
        for rule,chosen in links.items():
            head = ju['combine'](own,banks,chosen)[0]
            accepted = [(slot,actual) for row,answers in zip(chosen,truth,strict=True)
                        for slot,actual in zip(row,answers,strict=True) if slot>=0]
            scores[rule] = dict(mark(head),used=len(accepted),right=sum(i==j for i,j in accepted),
                                possible=possible,assignment=[jo['digest'](np.asarray(a)) for a in chosen])
        remaining = ju['combine'](own,banks[1:],links['split'][1:])[0]
        cases[mode] = dict(scores=scores,single=mark(remaining),none=mark(own))
    return dict(seed=seed,threshold=t,false=fp,cases=cases)


def expected(sets):
    gold = sets[-1]
    return dict(schema='vw-confirm-1',published=0,size=len(gold),
                missing=sorted(set(range(150))-set(gold.tolist())),
                schools=[school(seed,sets) for seed in range(27848,27852)])


def verify(raw,measured):
    if wire(measured)+b'\n'!=raw:
        raise ValueError('different JX reserve, assignments, weights or outcomes')


def check(raw,path):
    verify(raw,expected(prepared(path)))
    print('JX verified 4 schools, 24 paired layouts')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: verify_jx.py record input_directory')
    check(Path(sys.argv[1]).read_bytes(),sys.argv[2])
