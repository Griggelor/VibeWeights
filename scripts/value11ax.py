"""Follow-up. Estimate the value of requesting a demonstration from previous outcomes."""
from collections import defaultdict
import argparse
from study11ax import (HERE,SEEDS,Student,Path,json,np,combined_prior,stream,OPS,good,basis,
                       seal,require,Observer)


def adaptive(w,priors,events,policy,scheduled=(),price=.25):
    ob=Observer(w,priors)
    # Counts of events, wrong provisional answers and wrong answers after asking.
    stats=defaultdict(lambda:np.zeros(3))
    scores={k:[0]*5 for k in ('all','first','switch','settled','return')}
    asked=[]
    for j,(key,name,x,task,phase,age) in enumerate(events):
        prob=ob.mem.forecast(key,priors[name],'recent')
        op=int(prob.argmax())
        cell=stats[(min(9,int(prob[op]*10)),ob.mem.n[key]>0)]
        n,errors,miss=cell
        # A question cannot be worth more than a perfect correction.
        risk=(errors+1)/(n+2)
        ask=(policy=='learn' and risk>price or policy=='random' and j in scheduled or
             policy=='active' and 1-prob[op]>.25)
        if ask:
            asked.append(j)
        # Reuse the same teacher and update as the main study. Forced answers
        # are logged even if the original confidence rule would abstain.
        _,_,_,hit=ob.event(key,name,x,lambda u:OPS[task](*u),'random',ask)
        v=basis(x[None,:])[0]@w.T
        initial=bool(good(v[op],OPS[task](*x)))
        cell+=np.array([1,not initial,ask and not hit])
        for k in ['all','first' if phase==0 and age==0 else 'switch' if age==0 else 'settled']+(['return'] if phase>=3 else []):
            for i,val in enumerate((True,hit,ask,initial,initial and not hit)):
                scores[k][i]+=int(val)
    return asked,scores


def measure(root,states,i):
    seed=SEEDS[i]
    r=json.loads((HERE/f'{seed}-free-16384.json').read_text())
    s=Student.load(root,i,states/r['file'],r['token'])
    reps=json.loads((HERE/f'contrast{seed}.json').read_text())['representatives']
    vals=basis(s.pool)@s.book.w.T
    idx=[next(k for k,l in enumerate(reps) if good(v,vals[:,l]).all()) for v in vals.T]
    prior={k:np.bincount(idx,weights=v,minlength=len(reps)) for k,v in combined_prior(s.book,s.ids).items()}
    events=list(stream(seed+100000,4096,True))
    def run(policy,scheduled=()):
        return adaptive(s.book.w[reps],prior,events,policy,scheduled)
    q,row=run('learn')
    draw=set(np.random.default_rng([seed,949]).choice(len(events),len(q),replace=False))
    result=dict(learn=row,random=run('random',draw)[1],active=run('active')[1],recent=run('recent')[1])
    require(seal(*s.export())==r['token'],'value test mutation')
    return result


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','states','out'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    res=[measure(p.root,p.states,i) for i in range(len(SEEDS))]
    (p.out/'value.json').write_text(json.dumps(res,indent=1)+'\n')
