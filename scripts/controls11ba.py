"""Exploratory symmetric replay baselines. No change to the selected checkpoint."""
import numpy as np
from study11ba import (lessons,truth_for_control,D,Z,ROOT,load,write,teachers,lesson_space,soften,projector)
from evaluate11ba import scores,examination
from vibeweights.assimilate11ba import retain
from studio11ay import Studio


def main():
    student=Studio(ROOT)
    train,pool,names,y,parent=lessons()
    assert student.row['token']==parent==load(D/'protected.json')['parent']
    known=student.model.work.known
    assert set(train[:300])==set(known)
    assert all(known[s]==known[names[i]] for s,i in zip(train[:300],y.argmax(1)))
    _,_,vectors=lesson_space(train,pool)
    x=vectors(train+pool)
    k=x@x.T
    start=projector(x,k,y,[],[])
    t=teachers()
    ref,answers=truth_for_control()
    test,gold=examination()
    more=load(D/'followup.json')
    extra=more['old']+more['quantum']
    more_gold=np.r_[list(ref.values()),np.arange(len(names)-12,len(names))]
    queries=vectors(test+extra)
    report=[]
    for run in load(D/'decisions.json'):
        events=run['questions']
        ids=[e['index'] for e in events]
        def replies(key,arm=None):
            return np.stack([soften(np.array(t[arm or e['teacher']][key][e['index']])) for e in events])
        options=dict(weights=replies('weights'),context=replies('context'),direct=np.eye(len(names))[answers[ids]],
                     permuted=np.roll(replies('context'),1,axis=0),qwen=replies('context','qwen'),e5=replies('context','e5'))
        metrics={}
        for name,targets in options.items():
            f,_=retain(k,y,ids,targets)
            updated=projector(x,k,y,ids,targets)
            choices=(queries@((1-f)*start+f*updated)).argmax(1)
            metrics[name]=dict(factor=f,**scores(choices[:len(test)]==gold),
                               extra=int((choices[len(test):]==more_gold).sum()))
        report.append(dict(seed=run['seed'],controls=metrics))
    write(D/'controls.json',report)
    for k in report[0]['controls']:
        print(k,[s['controls'][k]['factor'] for s in report],
              np.mean([[s['controls'][k][m] for m in ['all','extra']] for s in report],0))


if __name__=='__main__':
    main()
