"""Read-only comparisons, including equivalence on the *training* domain only."""
import argparse
import json
from pathlib import Path
import numpy as np
from study11ax import (HERE,Student,SEEDS,prior,require,seal,unique_ids,combined_prior,compare,
                       corpus,Lexicon,decode,test_weights,combinations,good,basis)


def independent(root,states,i,reference=HERE):
    seed=SEEDS[i]
    r=json.loads((reference/f'{seed}-free-16384.json').read_text())
    p=Student.load(root,i,states/r['file'],r['token'])
    _,_,_,base=prior(root,i)
    tests={**corpus('a'),**corpus('b')}
    topics=list(tests.values())
    def evaluate(cues,canonical):
        labels={k:int(p.ids[v]) if canonical else v for k,v in cues.items()}
        ops=decode(Lexicon(labels,len(p.book.w)).predict(tests))
        return [test_weights(p.book.w,ops[:90],topics[:90]),test_weights(p.book.w,ops[90:],topics[90:])]
    audit={}
    for title,book in [('old',base),('trained',p.book)]:
        for keep in (False,True):
            for collapse in (False,True):
                cues={**book.cues,**(book.notes if keep else {})}
                audit[f'{title}-{int(keep)}-{int(collapse)}']=evaluate(cues,collapse)
    # Merge only routes that agree on all old training inputs within numerical tolerance.
    tr,te=combinations()
    z=basis(tr)@p.book.w.T
    candidates=[]
    ids=[]
    for j in range(len(p.book.w)):
        matches=[a for a,k in enumerate(candidates) if good(z[:,j],z[:,k]).all()]
        if not matches:
            matches=[len(candidates)]
            candidates.append(j)
        ids.append(matches[0])
    before=combined_prior(p.book,p.ids)
    compressed={}
    for text,v in before.items():
        compressed[text]=np.bincount(ids,weights=v,minlength=len(candidates))
    raw=compare(p.book.w,before,seed)
    pooled=compare(p.book.w[candidates],compressed,seed)
    require(seal(*p.export())==r['token'],'endpoint mutation')
    return dict(seed=seed,parent=r['token'],language=audit,representatives=candidates,raw=raw,pooled=pooled)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('states',type=Path)
    a.add_argument('index',type=int,choices=range(4))
    a.add_argument('--record',action='store_true')
    opt=a.parse_args()
    res=independent(opt.root,opt.states,opt.index,opt.states if opt.record else HERE)
    path=f"contrast{res['seed']}.json"
    if opt.record:
        (opt.states/path).write_text(json.dumps(res,indent=1)+'\n')
    else:
        require(res==json.loads((HERE/path).read_text()),'contrast drift')
    print(path,len(res['representatives']),flush=True)
