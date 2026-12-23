"""Run, freeze, then grade. A recipient gets programme statistics, never a source pupil."""
from pathlib import Path
import sys
import json
import hashlib
import tempfile
import numpy as np
from material11an import material
from vibeweights.autonomy11an import Experience, METHODS, Routes, encode, digest, require, rehearse
from vibeweights.lesson11am import SEEDS
from vibeweights.specialist11an import diagnose
from vibeweights.school11ag import School

DATA = Path('docs/evidence/pt11')


def emit(tag,**record):
    line = 'PT11AN '+tag+' '+encode(record)
    require(len(line)<7400,'large record')
    print(line,flush=True)


def seal(obj):
    raw,meta = obj.save()
    return hashlib.sha256(raw+meta.encode()).hexdigest()


def train_line(seed,kind,train,monitor,feedback,weights,n,prior=None,forced=None,
               resume=False,exclude=()):
    obj = Experience(seed,train,weights,kind,prior,exclude)
    snapshots = [obj.pupil.save()]
    rows = []
    for t in range(n):
        if resume and t in (n//3-1,n//2,2*n//3+1):
            saved = obj.save()
            obj = Experience.load(saved,train)
            require(saved==obj.save(),'faulty checkpoint')
        obj.layout(n)
        row = obj.step(monitor,feedback,forced[t] if forced else None)
        rows.append(row)
        if (t+1)%(n//6)==0:
            snapshots.append(obj.pupil.save())
    bank = obj.known.bank()
    for c in range(3):
        other = Routes.load(snapshots[-1])
        rehearse(other,bank,[(c+1)%3,(c+2)%3]*12,np.random.default_rng([seed,c,517]))
        snapshots.append(other.save())
    return obj,rows,snapshots


def counts(runs):
    return [sum(len(q['ids']) for q in runs if q['c']==c) for c in range(3)]


def application(net,feedback,test):
    # A new balanced binary decision per subject with three supporting labels per class.
    correct = []
    bits = ((1,0,0,1,1,0),(0,1,0,1,0,1),(1,1,0,0,1,0))
    for c,((x,y),(xx,yy)) in enumerate(zip(feedback,test)):
        ix = np.concatenate([np.flatnonzero(y==k)[-3:] for k in range(6)])
        features = net.forward(c,x[ix])[0]
        labels = 2*np.array(bits[c])[y[ix]]-1
        w = np.linalg.solve(features.T@features+.5*np.eye(features.shape[1]),features.T@labels)
        pred = net.forward(c,xx)[0] @ w > 0
        correct.append(int((pred==np.array(bits[c])[yy]).sum()))
    return correct


def grade(snaps,test,feedback):
    history,hits = [],[]
    for i,raw in enumerate(snaps):
        net = Routes.load(raw)
        fields = range(3) if i<7 else [i-7]
        history.append([net.error(c,test[c]) for c in fields])
        hits.append([int((net.scores(c,test[c][0]).argmax(1)==test[c][1]).sum()) for c in fields])
    return dict(loss=history[:7],hits=hits[:7],late=[v[0] for v in history[7:]],
                retained=[v[0] for v in hits[7:]],
                application=application(Routes.load(snaps[6]),feedback,test))


def revision(seed,data,weights,n,normal):
    """Withdraw the first answer from the beginning and test for residual influence."""
    obj,rows,snaps = normal
    train,monitor,feedback = data[:3]
    replay = train_line(seed,'live',train,monitor,feedback,weights,n,resume=True)
    require(obj.save()==replay[0].save() and rows==replay[1] and snaps==replay[2],
            'restart changed future decisions')
    first = next(r for r in rows if r['ids'])
    c,i = first['c'],first['ids'][0]
    reduced = train_line(seed,'live',train,monitor,feedback,weights,n,exclude=[(c,i)])
    censored = list(train)
    x,y = (a.copy() for a in train[c])
    x[i],y[i] = 0,(int(y[i])+1)%6
    censored[c] = x,y
    altered = train_line(seed,'live',censored,monitor,feedback,weights,n,resume=True,exclude=[(c,i)])
    require(reduced[0].save()==altered[0].save() and reduced[1:]==altered[1:] and
            i not in reduced[0].known.ids[c] and seal(reduced[0])!=seal(obj),'withdrawal failed')
    return dict(removed=[c,i],time=first['t'],original=seal(obj),reloaded=seal(replay[0]),
                withdrawn=seal(reduced[0]),altered=seal(altered[0]),history=digest(rows),
                censored_history=digest(reduced[1]),restarts=3)


def course(root,seed,stage,data,weights,prior=None):
    train,monitor,feedback,test,meta = data
    n = 144 if not stage else 96
    modes = METHODS if not stage else ('live','cold','cycle','weak')
    trials = {}
    forced = None
    for name in modes:
        trial = train_line(seed,'live' if name=='cold' else name,train,monitor,feedback,
                           weights,n,prior if name=='live' else None,forced if name=='matched' else None)
        trials[name] = trial
        if name=='live':
            forced = [(r['c'],r['ids']) for r in trial[1]]
        if name=='matched':
            require(forced==[(r['c'],r['ids']) for r in trial[1]],'unmatched sequence')
    active,rows,_ = trials['live']
    transfer = encode(active.method.save())
    revision_check = None if stage else revision(seed,data,weights,n,trials['live'])
    # Complete all training and freeze the outgoing method before any exam.
    for name,(obj,events,states) in trials.items():
        stats = grade(states,test,feedback)
        emit('RESULT',root=root,seed=seed,stage=stage,mode=name,manifest=meta['digest'],
             turns=n,confirmed=counts(events),schedule=digest([(r['c'],r['ids']) for r in events]),
             steps=sum(r['steps']+4 for r in events),subjects=[sum(r['c']==c for r in events)
             for c in range(3)],programs=len(obj.method.programs),used=len(set(r['program'] for r in events)),
             incoming=digest(prior) if name=='live' and prior else None,
             outgoing=digest(obj.method.save()),**stats)
    for t in range(0,n,8):
        emit('EVENTS',root=root,seed=seed,stage=stage,rows=rows[t:t+8])
    if not stage:
        emit('PROOF',root=root,**revision_check)
        for i in range(0,len(transfer),5800):
            emit('METHOD',root=root,offset=i,part=transfer[i:i+5800])
        diagnostic = diagnose(active.pupil,active.known.bank(),monitor,feedback,test,seed)
        emit('EXPANSION',root=root,**diagnostic)
    return active,transfer


def protected(seed,folder,data,weights):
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
        active,transfer = course(seed,seed,0,data,weights)
        school.heads['autonomy'] = active.pupil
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
    emit('CORE',root=seed,protection=proof,text=len(labels)*128)
    return transfer


if __name__ == '__main__':
    phase,index,target = sys.argv[1:]
    root = SEEDS[int(index)]
    recipe = json.loads((DATA/'experience11am'/f'recipe{root}.json').read_text())['learned']
    if phase=='source':
        with tempfile.TemporaryDirectory() as work:
            Path(target).write_text(protected(root,Path(work),material(0),recipe))
    elif phase=='receive':
        second = material(1)
        for i in range(2):
            course(root,31000+2*int(index)+i,1,second,recipe,json.loads(Path(target).read_text()))
    else:
        raise ValueError('bad phase')
