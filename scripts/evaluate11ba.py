"""Reopen a single child on an isolated interpreter, score outside the child."""
from tempfile import TemporaryDirectory
import shutil,subprocess,sys
from study11ba import D,Z,ROOT,SEEDS,load,write,digest,course,truth_for_control,lessons
import json
import numpy as np
from quantum11ba import simulator,matrices,metatrain,osc
from vibeweights.assimilate11ba import predict,rms,score_gaps


def examination():
    ref,_=truth_for_control()
    old=load(Z/'predictions.json')
    q=load(Z/'questions.json')
    english=load(Z/'english.json')
    extra=load(D/'exam.json')
    assert list(english)==list(ref)
    tests=sum([q[k] for k in ('a','b','motion','fresh')],[])+list(english.values())+extra['old']
    gold=old['gold']+list(ref.values())*2
    for i,group in enumerate(extra['quantum']):
        tests+=group
        gold+=[len(old['sources'])+i]*len(group)
    assert len(tests)==len(gold)==336
    train,pool,*_=lessons()
    canon=lambda t:''.join(c for c in t.casefold() if c.isalpha())
    overlap=set(map(canon,tests))&set(map(canon,train+pool))
    if overlap:
        raise ValueError(overlap)
    return tests,np.array(gold)


def restart(file,texts,points):
    with TemporaryDirectory() as tmp:
        folder=type(D)(tmp)
        shutil.copyfile(ROOT/'src/vibeweights/child11ba.py',folder/'worker.py')
        shutil.copyfile(file,folder/'child.json')
        assert sorted(f.name for f in folder.iterdir())==['child.json','worker.py']
        result=subprocess.run([sys.executable,'-I','-S','-B','-X','utf8','worker.py','--worker'],
                cwd=folder,input=json.dumps(dict(texts=texts,points=points.tolist())),text=True,
                capture_output=True,timeout=60,env={})
        if result.returncode:
            raise ValueError(result.stderr[:600])
        return json.loads(result.stdout)


def scores(correct):
    return dict(old=int(correct[:228].sum()),ab=int(correct[:180].sum()),motion=int(correct[180:196].sum()),
        english=int(correct[228:288].sum()),english_old=int(correct[228:258].sum()),
        english_new=int(correct[258:288].sum()),held=int(correct[252:258].sum()+correct[282:288].sum()),
        de_q=int(correct[288:].reshape(-1,4)[:,:2].sum()),en_q=int(correct[288:].reshape(-1,4)[:,2:].sum()),
        all=int(correct.sum()))


def numeric(seed,args,points,truth,worker,offset):
    nets,own,shuffle,a,b=args
    rng=np.random.default_rng(seed+2000)
    # Match the student's frequency basis for the supervised comparisons.
    w=nets[0][0][1]
    test=osc(points,w)
    def fit(x,target):
        h=osc(x,w)
        return test@np.linalg.solve(h.T@h+.001*np.eye(len(w)),h.T@target)
    examples=np.vstack((a,b))
    lessons=fit(examples,simulator(examples))
    samples=rng.uniform(-1,1,(128,2))
    donors=np.stack([g[0][2] for g in nets],axis=1)
    replies=osc(samples,w)@donors
    queries={n:fit(samples[:n],replies[:n]) for n in (16,48,128)}
    prior=score_gaps(a,simulator(a),points,truth)
    errors={}
    boundary=81
    for i,spec in own.items():
        ref=truth[:,i]
        actual=np.array(worker[str(offset+i)])
        diff=float(np.max(abs(actual-predict(spec,points))))
        assert diff<1.e-10
        errors[i]=dict(comparable=rms(actual-ref),rmse=rms(actual[:-boundary]-ref[:-boundary]),edge_max=float(max(abs(actual[-boundary:]-ref[-boundary:]))),
                worst=float(max(abs(actual-ref))),before=float(prior[i]),direct48=rms(lessons[:,i]-ref),
                original=rms(test@donors[:,i]-ref),broken=rms(test@nets[i][1][2]-ref),
                **{'query'+str(n):rms(v[:,i]-ref) for n,v in queries.items()})
    def residual(models):
        after=prior.copy()
        for i,spec in models.items():
            after[i]=rms(predict(spec,points)-truth[:,i])
        return float(after.mean())
    return dict(per_skill=errors,before=float(prior.mean()),active=residual(own),random=residual(shuffle),
                random_slots=list(shuffle),success=sum(e['rmse']<.03 for e in errors.values()))


def run():
    reader=metatrain()
    points=np.vstack([np.random.default_rng(216552).uniform(-1,1,(1024,2)),
                      np.stack(np.meshgrid(*[np.linspace(-1,1,9)]*2),-1).reshape(-1,2)])
    truth=matrices(points)
    delta=float(np.max(abs(truth-simulator(points))))
    assert delta<1.e-12
    logs,results=[],[]
    with TemporaryDirectory() as tmp:
        for index,seed in enumerate(SEEDS):
            state,log,(vectors,heads),args=course(seed,reader)
            logs.append(log)
            dest=type(D)(tmp)/'learned.json'
            write(dest,state)
            if not index:
                shutil.copyfile(dest,D/'child.json')
            texts,gold=examination()
            child=restart(dest,texts,points)
            preds={k:(vectors(texts)@v).argmax(1) for k,v in heads.items()}
            preds['restored']=np.array(child['labels'])
            correct={k:p==gold for k,p in preds.items()}
            stats={k:scores(c) for k,c in correct.items()}
            start,end=correct['start'],correct['restored']
            lost=scores(start&~end)
            fixed=scores(end&~start)
            vals=child['values']
            n=0
            attempts=0
            slots=0
            off=len(state['names'])-len(args[0])
            for i,label in enumerate(gold[288:]):
                slot=preds['restored'][288+i]
                slots+=int(str(label) in vals)
                if str(slot) in vals:
                    attempts+=1
                    # A coincidentally correct number obtained using a wrong route does not count.
                    n+=int(label==slot and abs(vals[str(slot)][i]-truth[i,label-off])<.03)
            numeric_result=numeric(seed,args,points,truth,vals,off)
            stats_={k:stats[k]['all'] for k in stats}
            print(seed,stats_,stats['restored'],'joint',n,'numeric',numeric_result['success'],flush=True)
            results.append(dict(seed=seed,sha256=digest(dest),bytes=dest.stat().st_size,
              language=stats,lost=lost,fixed=fixed,restored=preds['restored'].tolist(),
              changed=int((preds['restored']!=preds['active']).sum()),physics=numeric_result,
              joint=dict(correct=n,eligible=slots,attempted=attempts,total=48)))
    write(D/'decisions.json',logs)
    write(D/'results.json',dict(matrix_check=delta,labels=gold.tolist(),runs=results))


if __name__=='__main__':
    run()
