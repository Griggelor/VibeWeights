"""Teaching. No scored exam data enter this module."""
import hashlib
import json
from pathlib import Path
import numpy as np
from quantum11ba import simulator,candidates,metatrain,osc
from vibeweights.assimilate11ba import (lesson_space,decide,soften,projector,acquire,
                                       export,score_gaps,predict,rms)
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'docs/evidence/pt11/assimilation11ba'
Z=D.parent/'weights11az'
SEEDS=[11641,11642,11643,11644]
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',encoding='utf-8')


def lessons():
    src=load(Z/'lessons.json')
    q=load(D/'quantum.json')
    parent=load(ROOT/'data/catalog.json')['16521-free-8192']['token']
    train=load(Z/'questions.json')['train']+[t for row in q for t in row[1:4]]
    names=src['sources']+[row[1] for row in q]
    y=np.eye(len(names))[src['groups']+[i+len(src['sources']) for i in range(len(q)) for _ in range(3)]]
    pool=sum(load(D/'pool.json').values(),[])+[t for row in q for t in row[4:]]
    return train,pool,names,y,parent


def truth_for_control():
    src=load(Z/'lessons.json')
    labels=dict(zip(load(Z/'questions.json')['train'],src['groups'],strict=True))
    earlier=load(D.parent/'transfer11ax/lessons.json')
    ref={}
    for task,texts in earlier.items():
        values={labels[t] for t in texts}
        assert len(values)==1
        ref[task]=values.pop()
    answer=[ref[k] for k,v in load(D/'pool.json').items() for _ in v]
    answer+=[i+len(src['sources']) for i in range(len(load(D/'quantum.json'))) for _ in range(2)]
    return ref,np.array(answer)


def teachers():
    sources={}
    for name in ('e5','qwen'):
        t=load(D/(name+'.json'))
        for p in (Z/'lessons.json',Z/'questions.json',D/'pool.json',D/'quantum.json'):
            assert digest(p)==t['info']['input'][p.name]
        for kind in ('context','weights'):
            values=np.array(t[kind])
            if not np.isfinite(values).all() or values.shape!=(120,50):
                raise ValueError('bad teaching cache')
        sources[name]=t
    return sources


def course(seed,reader):
    train,pool,names,y,parent=lessons()
    words,scale,vectors=lesson_space(train,pool)
    x=vectors(train+pool)
    k=x@x.T
    t=teachers()
    calibration={key:v['info']['context'] for key,v in t.items()}
    def ask(key,index):
        return np.array(t[key]['context'][index])
    decisions=decide(k,y,ask,calibration,48,np.random.default_rng(seed))
    randomized=decide(k,y,ask,calibration,48,np.random.default_rng(seed+1000),random=True)
    ids=[u['index'] for u in decisions]
    def replies(events,mode):
        return np.array([soften(np.array(t[u['teacher']][mode][u['index']])) for u in events])
    soft=replies(decisions,'context')
    heads={'start':projector(x,k,y,[],[]),'active':projector(x,k,y,ids,soft)}
    r=np.random.default_rng(seed)
    nets=candidates(r)
    a=r.uniform(-1,1,(16,2))
    b=r.uniform(-1,1,(32,2))
    args=nets,reader,a,simulator(a),b,simulator(b),8,r
    own,history=acquire(*args)
    off=len(names)-len(nets)
    state=export(words,scale,heads['active'],names,{i+off:v for i,v in own.items()},parent)
    # Freeze the deployable state before opening the control labels.
    ref,answers=truth_for_control()
    heads['direct']=projector(x,k,y,ids,np.eye(len(names))[answers[ids]])
    heads['weights']=projector(x,k,y,ids,replies(decisions,'weights'))
    heads['permuted']=projector(x,k,y,ids,np.roll(soft,1,axis=0))
    heads['random']=projector(x,k,y,[u['index'] for u in randomized],replies(randomized,'context'))
    for key in t:
        heads[key]=projector(x,k,y,ids,np.stack([soften(ask(key,i)) for i in ids]))
    for count in (12,24,36):
        heads[str(count)]=projector(x,k,y,ids[:count],soft[:count])
    shuffled,_=acquire(*args,random=True)
    log=dict(seed=seed,questions=decisions,random_questions=randomized,physics=history,
                      correct_teacher=sum(int(e['taught']==answers[e['index']]) for e in decisions))
    # Object references for evaluation live only in the parent process.
    return state,log,(vectors,heads),(nets,own,shuffled,a,b)
