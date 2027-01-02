"""Exploratory offline analogy. Old heads only, no access to the origin examiner
during transfer, no new questions, no writes into a learner or the world core.
"""
from itertools import permutations, combinations
import json
from random import Random
import numpy as np
from study63 import HERE,g,z,s,old,PARAMS,tasks,replay

PAIRS = list(combinations(range(6),2))


def rename(head, order):
    """Output at x equals the source evaluated on x[order]."""
    if sorted(order)!=list(range(6)) or not z.h.valid(head):
        raise ValueError('bad analogy')
    w = head['weights']
    out = [0]*len(w)
    for i,k in enumerate(order):
        out[k] = w[i]
    if len(w)>6:
        for i,(a,b) in enumerate(PAIRS):
            pair = tuple(sorted((order[a],order[b])))
            out[6+PAIRS.index(pair)] = w[6+i]
    return dict(kind=head['kind'],weights=out,bias=head['bias'])


def memory():
    # N62 local only. Check learned cells against the original published hashes.
    saved = json.loads((HERE.parent/'validation'/'result.json').read_bytes())
    for i,(a,b,_,judge,_) in enumerate(old.tasks()):
        row = saved['result']['local']['rows'][i]
        head = replay(a,b,[],{x:judge(x) for x in row['queries']})
        if g.digest(head)!=row['id']:
            raise ValueError('unmatched memory')
        yield head


def variants(heads, mode):
    rng = Random(63)
    seen = set()
    for i,head in enumerate(heads):
        if mode=='scrambled':
            # Destroy structure but retain each head's histogram of weights.
            head = {**head,'weights':head['weights'][:]}
            rng.shuffle(head['weights'])
        orders = permutations(range(6)) if mode!='direct' else [tuple(range(6))]
        for order in orders:
            cell = rename(head,order)
            tag = g.digest(cell)
            if tag not in seen:
                seen.add(tag)
                yield cell,i,order


def closest(bank,lesson):
    # Search only on the first 20 real observations. Ties prefer sparse heads.
    x = np.array([z.h._features(k,'hidden')+[1] for k in lesson])
    weights = [h['weights']+[0]*(21-len(h['weights']))+[h['bias']] for h,_,_ in bank]
    errors = ((np.asarray(weights)@x.T>1e-10)!=list(lesson.values())).sum(axis=1)
    j = min(range(len(bank)),key=lambda i:(int(errors[i]),np.count_nonzero(weights[i]),i))
    return bank[j]


def run():
    data = list(tasks())
    logged = json.loads((HERE/'result.json').read_bytes())
    heads = list(memory())
    cells,stats = {},{}
    for mode in ('direct','scrambled','analogy'):
        bank = list(variants(heads,mode))
        rows = []
        for i,(a,b,_,judge,exam) in enumerate(data):
            keys = logged['rows'][i]['lessons']['63']
            fit = {x:judge(x) for x in keys[:20]}
            checks = {x:judge(x) for x in keys[20:]}
            if len(fit)!=20 or len(checks)!=4 or set(keys)-set(a+b) or set(fit)&set(checks):
                raise ValueError('wrong question budget')
            (candidate,source,order) = closest(bank,fit)
            local = replay(a,b,[],fit)
            def loss(head):
                return sum(g.infer(head,x)!=y for x,y in checks.items())
            base = replay(a,b,[],{**fit,**checks})
            if g.digest(base)!=logged['rows'][i]['methods']['63-self']['id']:
                raise ValueError('unmatched control')
            for head in (candidate,base):
                cells[g.digest(head)] = head
            rows.append(dict(source=source+1,order=order,proposed=g.digest(candidate),
                             base=g.digest(base),checks=[loss(local),loss(candidate)],
                             accepted=loss(candidate)<loss(local)))
        stats[mode] = dict(size=len(bank),rows=rows)
    cold = s.old.s.evaluate_later(cells,data[0][-1])
    for name,obj in stats.items():
        for row,(_,_,_,judge,exam) in zip(obj['rows'],data,strict=True):
            for key in ('base','proposed'):
                row[key+'_hits'] = sum(y==judge(x) for x,y in zip(exam,cold[row[key]],strict=True))
            row['hits'] = row['proposed_hits'] if row['accepted'] else row['base_hits']
        obj['total'] = sum(r['hits'] for r in obj['rows'])
        print(name,obj['size'],obj['total'],[(i+1,r['base_hits'],r['proposed_hits'])
              for i,r in enumerate(obj['rows']) if r['accepted']])
    return stats


if __name__=='__main__':
    s.old.save(HERE/'reflection.json',run())
