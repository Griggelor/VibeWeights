"""Learn a portable exercise generator from consequences on a source pupil."""
import numpy as np
from .course11ai import require
from .course11ak import Pupil

SEEDS = (16521, 16522, 17521, 17522)
METHODS = ('learned', 'initial', 'random', 'hard')
SIZE = 10*6 + 6*2


def recipe(weights):
    w = np.asarray(weights, float)
    require(w.shape == (SIZE,) and np.isfinite(w).all(), 'invalid recipe')
    return w[:60].reshape(10,6), w[60:].reshape(6,2)


def rehearse(net, data, subjects, rng):
    for c in subjects:
        x,y = data[c]
        i = rng.choice(len(y),24,replace=False)
        net.update(c,x[i],y[i])


def draft(net, c, data, weights, rng, seen, method='learned'):
    """A proposal is a feature-space rehearsal, never an additional observation."""
    require(method in METHODS,'unknown generator')
    x,y = data
    a = rng.permutation(len(y))
    b = np.empty_like(a)
    for k in np.unique(y):
        ids = np.flatnonzero(y[a]==k)
        require(len(ids)>1,'single example')
        b[ids] = a[np.roll(ids,rng.integers(1,len(ids)))]
    p = net.scores(c,x)
    truth = p[np.arange(len(y)),y]
    margin = np.diff(np.sort(p)[:,-2:],axis=1).ravel()
    features = np.column_stack((np.ones(len(y)), 1-truth[a], 1-truth[b],
                                margin[a], margin[b], (p[a]*p[b]).sum(1),
                                (p[a].argmax(1)!=y[a]), (p[b].argmax(1)!=y[b]),
                                np.tanh(np.mean((x[a]-x[b])**2,axis=1)), 1/(1+seen[a])))
    hidden,out = recipe(weights)
    priority,mix = (np.tanh(features @ hidden) @ out).T
    if method == 'random':
        priority = np.zeros(len(y))
    if method == 'hard':
        priority = -np.log(truth[a].clip(1e-12))
    take = np.argsort(priority+rng.gumbel(size=len(a)))[-24:]
    left,right = a[take],b[take]
    fraction = .25*(1+np.tanh(mix[take]))
    if method in ('random','hard'):
        fraction[:] = 0
    return left,right,fraction


def practice(net,c,data,weights,rng,steps,method='learned'):
    x,y = data
    seen = np.zeros(len(y))
    fractions = []
    for _ in range(steps):
        a,b,f = draft(net,c,data,weights,rng,seen,method)
        net.update(c,x[a]+f[:,None]*(x[b]-x[a]),y[a])
        seen[a] += 1
        fractions.extend(f)
    return dict(anchors=int(np.count_nonzero(seen)), mean_mix=float(np.mean(fractions)),
                mixtures=int(np.count_nonzero(fractions)))


def fit_recipe(train, validation, seed):
    rng = np.random.default_rng(seed)
    initial = rng.normal(0,.35,SIZE)
    params = initial.copy()
    trace = []
    # Restart pupils so gradients do not all come from an already fluent learner.
    for r in range(16):
        if r%4 == 0:
            live = Pupil('shared',seed+100+r)
            rehearse(live,[train],[0]*12,rng)
        state = live.save()
        directions = rng.normal(size=(4,SIZE))
        costs = []
        for d in directions:
            pair = []
            for sign in (-1,1):
                child = Pupil.load(state)
                practice(child,0,train,params+sign*.25*d,
                         np.random.default_rng([seed,r]),6)
                pair.append(child.error(0,validation))
            costs.append(pair)
        diff = np.subtract(*np.array(costs).T)
        gradient = diff @ directions
        params += .45*gradient/max(1e-8,np.linalg.norm(gradient))
        practice(live,0,train,params,np.random.default_rng([seed,r]),6)
        trace.append(dict(trials=costs,loss=live.error(0,validation)))
    return dict(initial=initial.tolist(),learned=params.tolist(),trace=trace,
                foundation=4*12, trials=16*8*6, accepted_steps=16*6)


def apply_recipe(seed, train, weights):
    """No monitor, validation split or exam is accessible during transfer."""
    net = Pupil('shared',seed+50000)
    rehearse(net,train,list(range(3))*24,np.random.default_rng(seed+300))
    for c in range(3):
        for method in METHODS:
            clone = Pupil.load(net.save())
            stats = practice(clone,c,train[c],weights['initial' if method=='initial' else 'learned'],
                             np.random.default_rng([seed,c,41]),32,method)
            early = clone.save()
            rehearse(clone,train,[(c+1)%3,(c+2)%3]*8,np.random.default_rng([seed,c,42]))
            yield c,method,stats,(net.save(),early,clone.save())
