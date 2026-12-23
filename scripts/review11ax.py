"""Run independent diagnostics on copies. No test label is used for model selection."""
import argparse
from copy import copy
from study11ax import (HERE,SEEDS,Student,Path,json,np,OPS,good,basis,corpus,combinations,seal,require,
                       Lexicon,decode,test_weights)
from material11ax import represented,prior,TASKS
from dialog11aw import QUERIES
from vibeweights.review11ax import simplify,validate
from sheets11ax import check,generate


def assess(root,states,i,data):
    r=json.loads((HERE/f'{SEEDS[i]}-free-16384.json').read_text())
    s=Student.load(root,i,states/r['file'],r['token'])
    _,_,_,old=prior(root,i)
    w,den=simplify(s.book.w,s.pool)
    vocab={k:int(s.ids[v]) for k,v in s.book.cues.items()}
    notes={k:int(s.ids[v]) for k,v in s.book.notes.items()}
    use,scores=validate(vocab,notes,len(w),s.seed)
    v=copy(s)
    v.book=copy(s.book)
    v.book.w=w
    fixed=check(v,data)
    if not use:
        v.book.notes={}
    mixed=check(v,data) if not use else fixed
    ref={**corpus('a'),**corpus('b')}
    x=combinations()[1]
    bank=represented(s.book)
    agreement=np.array([s.ids[bank[k]] for k in ref.values()])
    routes={}
    for name,cues in [('old',old.cues),('full',{**vocab,**notes}),('cues',vocab)]:
        ids=decode(Lexicon(cues,len(w)).predict(ref))
        exact=(ids>=0)&(s.ids[ids]==agreement)
        routes[name]=dict(correct=int(exact.sum()),by_author=[int(a.sum()) for a in np.split(exact,2)],
          hits=test_weights(s.book.w,ids,list(ref.values())),
          errors=[j for j in range(len(ref)) if not exact[j]])
    legacy={q:int(good(basis(x)@s.book.w[o],TASKS[QUERIES.index(q)//2][3](*x.T)).sum())
            for q,o in s.book.notes.items()}
    require(seal(*s.export())==r['token'],'changed endpoint')
    return dict(validation=scores.tolist(),notes_vote=use,denominator=den.tolist(),
                legacy=legacy,routes=routes,fixed=fixed,mixed=mixed)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','states','out'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    data=generate(p.root)
    result={seed:assess(p.root,p.states,i,data) for i,seed in enumerate(SEEDS)}
    (p.out/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
