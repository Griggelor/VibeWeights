"""Follow-up. Keep primary results intact. No score labels used in fitting."""
from tempfile import TemporaryDirectory
import numpy as np
from study11ba import (lessons,lesson_space,teachers,soften,projector,load,D,write,digest,
                      truth_for_control,SEEDS)
from evaluate11ba import examination,restart,scores
from vibeweights.assimilate11ba import retain,export


def prepare():
    train,pool,names,y,parent=lessons()
    words,scale,vectors=lesson_space(train,pool)
    x=vectors(train+pool)
    k=x@x.T
    t=teachers()
    base=projector(x,k,y,[],[])
    models=[]
    for row in load(D/'decisions.json'):
        state={}
        check={}
        for field in ('questions','random_questions'):
            events=row[field]
            ids=[e['index'] for e in events]
            targets=np.stack([soften(np.array(t[e['teacher']]['context'][e['index']])) for e in events])
            factor,report=retain(k,y,ids,targets)
            new=projector(x,k,y,ids,targets)
            key='free' if field=='questions' else 'random'
            state[key]=new
            state[key+'_guard']=(1-factor)*base+factor*new
            check[key]=dict(factor=factor,search=report)
        models.append((dict(start=base,**state),check))
    old=load(D/'child.json')
    assert old['names']==names and old['parent']==parent
    child=export(words,scale,models[0][0]['free_guard'],names,old['skills'],parent)
    write(D/'protected.json',child)
    return vectors,models


def followup():
    vectors,models=prepare()
    test,gold=examination()
    fresh=load(D/'followup.json')
    ref,_=truth_for_control()
    count=len(load(D/'quantum.json'))
    off=len(lessons()[2])-count
    extra=fresh['old']+fresh['quantum']
    more=np.r_[list(ref.values()),np.arange(off,off+count)]
    assert not set(extra).intersection(test+lessons()[0]+lessons()[1])
    points=np.random.default_rng(69232).uniform(-1,1,(48,2))
    from quantum11ba import matrices
    true=matrices(points)
    nums=restart(D/'protected.json',test+extra,points)
    x=vectors(test+extra)
    report=[]
    for index,(heads,check) in enumerate(models):
        pred={key:(x@v).argmax(1) for key,v in heads.items()}
        if index==0:
            pred['restart']=np.array(nums['labels'])
        metrics={}
        for k,labels in pred.items():
            c=labels[:len(test)]==gold
            more_c=labels[len(test):]==more
            metrics[k]=dict(scores(c),extra=int(more_c.sum()),extra_math=int(more_c[:30].sum()),
                            extra_held=int(more_c[24:30].sum()),extra_q=int(more_c[30:].sum()),
                            losses=int((~c&(pred['start'][:len(test)]==gold)).sum()))
            if k=='restart':
                joint=sum(int(g==a and str(g) in nums['values'] and
                           abs(nums['values'][str(g)][j]-true[j,g-off])<.03)
                           for j,(g,a) in enumerate(zip(gold[-48:],labels[288:336])))
                metrics[k]['joint']=joint
        report.append(dict(seed=SEEDS[index],replay=check,metrics=metrics,
                           predictions={k:v.tolist() for k,v in pred.items()}))
        print(SEEDS[index],check['free']['factor'],check['random']['factor'],
              [(k,v['all'],v['held'],v['extra'],v['losses']) for k,v in metrics.items()])
    write(D/'followup-results.json',dict(gold=more.tolist(),runs=report,sha256=digest(D/'protected.json')))


if __name__=='__main__':
    followup()
