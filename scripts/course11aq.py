"""Renew the selected private specialist, preserving every AP branch."""
import tempfile
import sys
import json
from pathlib import Path
import numpy as np
from discover11ap import School
from continue11aq import (SEEDS,DEST,recover,windows,sensor_cases,selected,fingerprint,
                          digest,query,answer,require,Reflect)
from study11aq import emit,report,batches,train
from rewards11aq import experiment


def withdrawal(start,x,y,seed):
    steps = batches(len(y),seed,320)
    index = int(steps[0][0])
    schedule = [ids[ids!=index] for ids in steps]
    one = train(start.copy(),x,y,schedule)
    change_x,change_y = x.copy(),y.copy()
    change_x[index],change_y[index] = np.nan,np.nan
    two = train(start.copy(),change_x,change_y,schedule,resume=True)
    require(one.save()==two.save(),'withdrawal leak')
    return index,digest(one.save())


def course(seed):
    pupil,obj,cache,proof = recover(seed)
    key = selected(proof)
    raw = windows()
    parts = sensor_cases(pupil.net,key,raw)
    x,y = parts['train'][:2]
    start = Reflect(seed,x.shape[1],obj.experts.save()['experts'][key])
    expected = obj.experts.predict(key,x)
    require(all(np.array_equal(start.paths(x,d)[:,-1],expected) for d in (1,2,4,8)),
            'changed on expansion')
    old = [(r['t'],r['key']) for r in obj.rows if r['action']=='ask']
    ids = [t for t,k in old if k==key]
    observed = query(cache[0][ids],key),answer(cache[1][ids],key)
    before = {k:obj.experts.predict(k,query(cache[0],k)) for k in proof['goals']}
    models,controller,fixed = report(seed,'sensor',start,parts,key,observed)
    experiment(start,parts,seed)
    i,reduced = withdrawal(start,x,y,seed)
    require(digest(models['mixed'].save())!=reduced,'withdrawal ineffective')
    require(fingerprint(pupil)==proof['origin'] and digest(obj.save())==proof['seals'][-1],
            'source changed')
    require(all(np.array_equal(v,obj.experts.predict(k,query(cache[0],k)))
                for k,v in before.items()),'specialist changed')
    emit('GUARD',seed=seed,key=key,old=proof['seals'][-1],origin=proof['origin'],
         removed=i,reduced=reduced,experts=len(before),checks=sum(map(len,before.values())),
         rare=sum(len(v) for k,v in before.items() if proof['goals'][k][0]<=5))
    return models['mixed']



def protected(seed,folder):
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
        active = course(seed)
        school.heads['depth'] = active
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
        protected(root,Path(work))
