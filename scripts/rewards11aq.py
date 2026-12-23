"""Learn an exercise valuation in sandbox trials, then spend equal budgets on new cases."""
import numpy as np
from study11aq import err,emit,digest,require


def describe(model,x):
    path = model.paths(x,4)
    first,final = path[:,0],path[:,-1]
    return np.column_stack([np.ones(len(x)),first.mean(1),first.std(1),
        np.sqrt((final**2).mean(1)),np.sqrt(((final-first)**2).mean(1)),
        x.std(1),np.abs(x).mean(1),np.abs(first).max(1)])


def one_trial(start,x,y,index,following,probe):
    """Observation vs omission on disposable twins. No exam data."""
    a,b = start.copy(),start.copy()
    a.learn(x[[index]],y[[index]],2)
    def gain():
        return err(b.paths(x[probe],1)[:,0],y[probe])-err(a.paths(x[probe],1)[:,0],y[probe])
    early = gain()
    for j in following:
        for model in (a,b):
            model.learn(x[[j]],y[[j]],2)
    return early,gain()


def school(start,x,y,seed):
    # All random assignment precedes observations. No activity information.
    order = np.random.default_rng([seed,551]).permutation(len(x))
    sandbox,pool = order[:192],order[192:]
    require(len(pool)>=24,'insufficient events')
    teacher = start.copy()
    gram,rhs = .05*np.eye(8),np.zeros((8,2))
    blend = .5
    trials = []
    previous = np.zeros(8)
    total = np.zeros(32)
    n = 0
    for group in sandbox.reshape(8,24):
        ids,follow,probe = group[:12],group[12:16],group[16:]
        f = describe(teacher,x[ids])
        pred = f@np.linalg.solve(gram,rhs)
        own = pred[:,0]*(1-blend)+pred[:,1]*blend
        real = np.array([one_trial(teacher,x,y,i,follow,probe) for i in ids])
        for i,k in enumerate(ids):
            trials.append([int(k),float(pred[i,0]),float(pred[i,1]),float(own[i]),
                           float(real[i,0]),float(real[i,1]),float(blend)])
        # Learn whether immediate or delayed predictions have better anticipated
        # value, without fitting to this group's own predictions a second time.
        loss = np.mean((pred-real[:,1:2])**2,axis=0)
        blend = .65*blend+.35*float((loss[0]+1e-14)/(loss.sum()+2e-14))
        # AP-style reward, relative to the prior answer mean. Project it onto
        # the same observable features for a budget-matched ranking.
        out = teacher.paths(x[ids],1)[:,0]
        for j,i in enumerate(ids):
            null = err(total/max(n,1),y[i])
            previous += f[j]*np.tanh((null-err(out[j],y[i]))/(.05+null))
            total += y[i]
            n += 1
        gram += f.T@f
        rhs += f.T@real
        for i in follow:
            teacher.learn(x[[i]],y[[i]],2)
    # Only the 32 common updates survive. Freeze valuation before opening the pool.
    p = describe(teacher,x[pool])@np.linalg.solve(gram,rhs)
    score = dict(prior=describe(teacher,x[pool])@np.linalg.solve(gram,previous),now=p[:,0],later=p[:,1],own=p[:,0]*(1-blend)+p[:,1]*blend,
                 uniform=np.zeros(len(pool)))
    return teacher,pool,score,trials,blend


def experiment(start,parts,seed):
    x,y = parts['train'][:2]
    base,pool,scores,trials,blend = school(start,x,y,seed)
    arms = {}
    for name,value in scores.items():
        select = np.sort(np.argsort(-value,kind='stable')[:len(pool)//2])
        ids = pool[select]
        model = base.copy()
        for i in ids:
            model.learn(x[[i]],y[[i]],2)
        arms[name] = (model,ids,int((value>0).sum()))
    # What was missed? Look back only after committing choices. The two
    # diagnostic continuations cannot enter the surviving learners.
    chosen = set(arms['own'][1])
    omitted = [i for i in pool if i not in chosen]
    hypothetical = []
    for i in omitted:
        follow = [j for j in pool if j!=i][:4]
        probe = [j for j in pool if j!=i][4:12]
        hypothetical.append(one_trial(base,x,y,i,follow,probe))
    q,t = parts['test'][:2]
    for name,(model,ids,positive) in arms.items():
        emit('VALUE',seed=seed,name=name,ids=ids.tolist(),positive=positive,
             before=err(base.paths(q,1)[:,0],t),after=err(model.paths(q,1)[:,0],t))
    for j in range(0,len(trials),24):
        emit('TRIAL',seed=seed,block=j//24,trials=trials[j:j+24])
    emit('MISSED',seed=seed,blend=blend,pool=pool.tolist(),omitted=list(map(int,omitted)),
         gains=np.asarray(hypothetical).tolist())

