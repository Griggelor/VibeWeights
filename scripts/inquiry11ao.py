"""One uninterrupted course, sealed before any independent grading."""
import sys
import hashlib
import json
import tempfile
from pathlib import Path
import numpy as np
from material11ao import datasets
from observe11ao import emit,inspect,SEEDS,DATA,grade
from vibeweights.inquiry11ao import Pupil, MODES, Routes, encode, digest, require, rehearse, evaluate
from vibeweights.school11ag import School
from vibeweights.specialist11ao import diagnose

N = 288


def fingerprint(obj):
    raw,meta = obj.save()
    return hashlib.sha256(raw+meta.encode()).hexdigest()


def run(seed,mode,train,monitor,feedback,n=N,prior=None,body=None,stream=None,exclude=(),resume=False):
    require(n%6==0,'incomplete releases')
    obj = Pupil(seed,train,mode,prior,exclude,body,stream)
    states = [obj.net.save()]
    rows = []
    for t in range(n):
        if resume and t in (n//6-1,n//2,n-7):
            saved = obj.save()
            obj = Pupil.load(saved,train)
            require(saved==obj.save(),'faulty state')
        rows.append(obj.step(monitor,feedback,n))
        if (t+1)%(n//6)==0:
            states.append(obj.net.save())
    for c in range(3):
        other = Routes.load(obj.net.save())
        rehearse(other,obj.known.bank(),[(c+1)%3,(c+2)%3]*12,
                 np.random.default_rng([obj.stream,c,517]))
        states.append(other.save())
    return obj,rows,states


def verify(seed,train,monitor,feedback,live,n=N):
    obj,rows,states = live
    again = run(seed,'free',train,monitor,feedback,n,resume=True)
    require(obj.save()==again[0].save() and rows==again[1] and states==again[2],'restart drift')
    event = next(r for r in rows if r['q'])
    c,i = event['c'],event['q'][0]
    reduced = run(seed,'free',train,monitor,feedback,n,exclude=[(c,i)])
    censored = list(train)
    x,y = [a.copy() for a in train[c]]
    x[i],y[i] = 0,(int(y[i])+1)%6
    censored[c] = x,y
    altered = run(seed,'free',censored,monitor,feedback,n,exclude=[(c,i)],resume=True)
    require(reduced[0].save()==altered[0].save() and reduced[1:]==altered[1:] and
            i not in reduced[0].known.ids[c] and fingerprint(reduced[0])!=fingerprint(obj),
            'residual influence after removal')
    return dict(removed=[c,i],time=event['t'],original=fingerprint(obj),reloaded=fingerprint(again[0]),
                withdrawn=fingerprint(reduced[0]),altered=fingerprint(altered[0]),history=digest(rows))


def budget(rows):
    return dict(focus=[sum(r['c']==j for r in rows) for j in range(3)],
                follow=[sum(r['f']==j for r in rows) for j in range(3)],
                purchases=[sum(len(r['q']) for r in rows if r['c']==j) for j in range(3)],
                probes=sum(r['paid'] for r in rows),updates=sum(r['steps'] for r in rows),
                generated=sum(r['g'] for r in rows),adopted=sum(r['adopt'] for r in rows))


def course(seed,data,other):
    train,monitor,feedback,test,meta = data
    trials = {mode:run(seed,mode,train,monitor,feedback) for mode in MODES}
    live,events,_ = trials['free']
    method = encode(live.policy.save())
    proof = verify(seed,train,monitor,feedback,trials['free'])
    emit('RESTART',seed=seed,**proof)
    for i in range(0,len(method),5400):
        emit('POLICY',seed=seed,offset=i,part=method[i:i+5400])
    for i in range(0,len(events),8):
        emit('EVENTS',seed=seed,rows=events[i:i+8])
    for name,(obj,rows,states) in trials.items():
        stats = grade(states,test,feedback)
        for k in (0,3,6):
            pupil = Routes.load(states[k])
            emit('SKILL',seed=seed,mode=name,t=k*N//6,probe=inspect(pupil,other),
                 measured=evaluate(pupil,test).tolist())
        emit('RESULT',seed=seed,mode=name,manifest=meta,history=digest(rows),
             policy=digest(obj.policy.save()),**budget(rows),**stats)
    emit('DREAM',seed=seed,**diagnose(live.net,live.known.bank(),monitor,feedback,test,seed))
    return live.net


def protected(seed,folder,data,other):
    from course11ah import prepare_one
    from retention11ag import (reference,sealed,initial,restore,TURNS,panel,text_probe,text,
                               digest as proof_digest,encode as proof_encode,read,COUNT,audit)
    prepare_one((seed,folder))
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed),TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        reader = text_probe(t,book,x,old)
        baseline = {text(t,k):reader(text(t,k)) for k in labels}
        school = School(reader)
        active = course(seed,data,other)
        school.heads['inquiry'] = active
        for cue,answers in baseline.items():
            current = school.query(cue)
            require(all(np.array_equal(current[k],v) for k,v in answers.items()),'text drift')
        require(proof_digest(proof_encode(book))==ref['seals'][-1] and origin==ref['origin'] and
                proof_digest([t.base.state(),t.stock])==ref['frozen'],'frozen state changed')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g]==ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof==ref['proof'],'core drift')
    emit('CORE',seed=seed,protection=proof,text=len(labels)*128)



if __name__=='__main__':
    root = SEEDS[int(sys.argv[1])]
    with tempfile.TemporaryDirectory() as work:
        protected(root,Path(work),*datasets())
