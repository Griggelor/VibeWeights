"""One-way diagnostic. Load the sealed split only after all choices and training."""
import json
import sys
import numpy as np
from discover11ap import (SEEDS,DEST,parent,life,counts,episodes,emit,senses,query,answer,
                          fingerprint,digest,require,Explorer,replay,Routes)
from vibeweights.experts11ap import Experts
from vibeweights.explore11ap import parse
from vibeweights.measure11ap import assess,scale


def rotate(rows,keys):
    """Cyclic comparison over the discovered repertoire, matching ask times."""
    stream = iter(keys*(1+len(rows)//len(keys)))
    return [dict(r,key=next(stream)) if r['action']=='ask' else r for r in rows]


def shift(rows):
    """Destroy input/target correspondence within a goal, retaining all responses."""
    previous = {r['key']:r['t'] for r in rows if r['action']=='ask'}
    for r in rows:
        if r['action']=='ask':
            k,t = r['key'],r['t']
            yield k,t,previous[k]
            previous[k] = t


def mismatch(seed,cache,rows):
    experts = Experts(seed)
    for k,t,j in shift(rows):
        experts.learn(k,query(cache[0][t],k),answer(cache[1][j],k))
    return experts


def cross(seed,origin,train):
    """Keep the same memories, goals and observations up to the fork."""
    half = Explorer(seed,origin)
    for _ in range(360):
        half.step(train)
    state = half.save()
    for weights in ('kept','reset'):
        for method in ('kept','reset'):
            branch = Explorer.load(state,origin)
            if weights=='reset':
                branch.experts = Experts(seed)
            if method=='reset':
                branch.policy = {k:[0,0.,0.] for k in branch.policy}
            for _ in range(360,720):
                branch.step(train)
            yield weights+'_'+method,branch


def ridge(x,y,q):
    # Same ridge readout on standardized hand features, inherited representations
    # or existing private hidden units. One coefficient per support example.
    a,b = x.mean(0),y.mean(0)
    z = (x-a)/np.sqrt(x.shape[1])
    return ((q-a)/np.sqrt(x.shape[1]))@z.T@np.linalg.solve(
        z@z.T+.01*np.eye(len(z)),y-b)+b


def indexed(key,cache,ids=None):
    x,y = query(cache[0],key),answer(cache[1],key)
    return (x,y) if ids is None else (x[ids],y[ids])


def statistics(y,pred,mean,manifest):
    activity,people,_ = np.asarray(manifest).T
    scores = assess(y,pred,mean,activity)
    scores['people'] = {str(p):float(np.mean((pred[people==p]-y[people==p])**2))
                        for p in np.unique(people)}
    # Average over all other windows for the same person doing the same activity.
    # This preserves both activity and identity while removing exact timing.
    error = []
    for p in np.unique(people):
        for a in np.unique(activity):
            block = (people==p)&(activity==a)
            q,r = pred[block],y[block]
            m = ((q[:,None]-r[None,:])**2).mean(2)
            error.extend(m[~np.eye(len(m),dtype=bool)])
    scores['unpaired'] = float(np.mean(error))
    return scores



def residual(seed,cache,rows):
    """Same observations. Learn the residual around the running mean online."""
    experts = Experts(seed)
    means = {}
    for r in rows:
        if r['action']=='ask':
            k,t = r['key'],r['t']
            n,mu = means.get(k,(0,np.zeros(32)))
            val = answer(cache[1][t],k)
            mu = mu+(val-mu)/(n+1)
            experts.learn(k,query(cache[0][t],k),val-mu)
            means[k] = (n+1,mu)
    return experts


def prepare(seed,pupil,basic,data,x,manifest,proof):
    from resume11ap import checkpoint,restore
    origin = fingerprint(pupil)
    train = senses(pupil.net,x)
    old = senses(basic,x)
    random = Routes('private',seed)
    random.arrange(3)
    initial = senses(random,x)
    obj,seals = life(seed,origin,train,True)
    require(proof['seals']==seals and proof['manifest']==digest(manifest) and
            proof['history']==digest(obj.rows),'exploration changed')
    payload = checkpoint(pupil,obj,digest(manifest))
    parent_copy,obj = restore(payload,data[0],proof,6)
    require(fingerprint(parent_copy)==origin,'failed to resume course')
    rows = obj.rows
    keys = sorted(counts(rows))
    cycle = rotate(rows,keys)
    heads = dict(live=obj.experts,residual=residual(seed,train,rows),cycle=replay(seed,train,cycle),
                 slow=replay(seed,train,rows,'slow'),fixed=replay(seed,train,rows,'fixed'),
                 mismatched=mismatch(seed,train,rows),basic=replay(seed,old,rows),
                 random=replay(seed,initial,rows),untrained=Experts(seed))
    if seed==16521:
        for name,drop in [('arm',[0,1]),('others',[2])]:
            reduced = train[0].copy()
            reduced[:,drop] = 0.
            heads[name] = replay(seed,(reduced,train[1]),rows)
    previous = [replay(seed,train,rows[:j]) for j in range(120,720,120)]
    forks = dict(cross(seed,origin,train))
    require(forks['kept_kept'].save()==obj.save(),'main branch changed')
    # Recreate actual pre-feedback predictions without giving demonstrations feedback.
    copy = Experts(seed)
    shows = {}
    for r in rows:
        t,k = r['t'],r['key']
        if not k:
            continue
        inp = query(train[0][t],k)
        pred = copy.predict(k,inp)
        require(digest(pred.tolist())==r['forecast'],'different prediction')
        actual = answer(train[1][t],k)
        if r['action']=='ask':
            copy.learn(k,inp,actual)
        else:
            shows.setdefault(k,[]).append(float(np.mean((pred-actual)**2)))
    require(copy.save()==obj.experts.save(),'demonstrations leaked into training')
    return obj,train,heads,previous,forks,random,shows,counts(cycle),len(payload)


def observed(rows,key):
    return [r['t'] for r in rows if r['action']=='ask' and r['key']==key]


def run_confirm(seed,selected):
    pupil,basic,data = parent(seed)
    raw,log = episodes('explore')
    proof = next(r for r in json.loads((DEST/'life.json').read_text()) if r['seed']==seed)
    obj,train,heads,previous,forks,random,shows,cycle,size = prepare(seed,pupil,basic,data,raw,log,proof)
    key = selected
    keys = sorted(counts(obj.rows))
    require(key==min(keys,key=lambda g:(-counts(obj.rows)[g][1],-counts(obj.rows)[g][0],g)),
            'different candidate')
    ids = observed(obj.rows,key)
    tx,ty = indexed(key,train,ids)
    mean = ty.mean(0)
    dev,dlog = episodes('witness')
    dx,dy = indexed(key,senses(pupil.net,dev))
    amplitude = scale(dy,obj.experts.predict(key,dx),mean)
    # No more training or selection. Development inputs do not train the reader.
    sealed,examlog = episodes('sealed')
    require(len({p for a,p,t in log+dlog+examlog})==8 and
            all(p<=4 for a,p,t in log) and all(5<=p<=6 for a,p,t in dlog)
            and all(7<=p<=8 for a,p,t in examlog),'people overlap')
    exam = senses(pupil.net,sealed)
    q,y = indexed(key,exam)
    forecasts = {k:e.predict(key,q) for k,e in heads.items() if k not in ('basic','random')}
    for name,net in [('basic',basic),('random',random)]:
        forecasts[name] = heads[name].predict(key,query(senses(net,sealed)[0],key))
    if seed==16521:
        for name,drop in [('arm',[0,1]),('others',[2])]:
            reduced = exam[0].copy()
            reduced[:,drop] = 0.
            forecasts[name] = heads[name].predict(key,query(reduced,key))
    forecasts['residual'] += mean
    offset = obj.experts.predict(key,tx).mean(0)
    forecasts['recentered'] = mean+forecasts['live']-offset
    forecasts['calibrated'] = mean+amplitude*(forecasts['live']-mean)
    forecasts['refit'] = ridge(obj.experts.features(key,tx),ty,obj.experts.features(key,q))
    forecasts['input'] = ridge(tx,ty,q)
    forecasts['raw'] = ridge(query(raw[:,0],key)[ids],ty,query(sealed[:,0],key))
    forecasts['constant'] = np.broadcast_to(mean,y.shape)
    sources,lag,to = parse(key)
    if lag and to in sources:
        forecasts['persist'] = exam[1][:,0,to]
    for name,pred in forecasts.items():
        emit('CONTROL',seed=seed,name=name,key=key,**statistics(y,pred,mean,examlog))
    for k in keys:
        indices = observed(obj.rows,k)
        inputs,targets = indexed(k,exam)
        mu = answer(train[1],k)[indices].mean(0)
        series = []
        for e in previous+[obj.experts]:
            pred = e.predict(k,inputs)
            series.append(float(np.mean((pred-targets)**2)))
        def loss(e):
            return float(np.mean((e.predict(k,inputs)-targets)**2))
        emit('TRAJECTORY',seed=seed,key=k,steps=len(indices),shows=shows.get(k,[]),
             null=float(np.mean((targets-mu)**2)),series=series,
             centered=float(np.mean((mu+obj.experts.predict(k,inputs)-
                      obj.experts.predict(k,query(train[0][indices],k)).mean(0)-targets)**2)),
             cycle=loss(heads['cycle']),cycle_steps=cycle.get(k,[0])[0],
             broken=loss(heads['mismatched']),updates=[sum(i<j for i in indices) for j in range(120,721,120)])
    for name,branch in forks.items():
        errors = {}
        for k in keys:
            inp,correct = indexed(k,exam)
            errors[k] = float(np.mean((branch.experts.predict(k,inp)-correct)**2))
        tail = branch.rows[360:]
        emit('TRANSFER',seed=seed,name=name,key=key,losses=errors,history=digest(tail),
             updates=sum(r['action']=='ask' for r in tail),choices=counts(tail))
    require(fingerprint(pupil)==proof['origin'] and digest(obj.save())==proof['seals'][-1],
            'testing altered the pupil')
    emit('CONFIRM',seed=seed,key=key,amplitude=amplitude,manifest=[digest(m) for m in (log,dlog,examlog)],
         resumed=size,state=proof['seals'][-1],steps=len(ids),exam=len(y),dev=len(dx))



if __name__=='__main__':
    selected = {16521:'012>12',16522:'0>03',17521:'2>12',17522:'0>04'}
    seed = SEEDS[int(sys.argv[1])]
    run_confirm(seed,selected[seed])
