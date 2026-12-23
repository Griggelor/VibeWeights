"""Paired, private growth. All grading is downstream of training and routing."""
import sys
import json
import numpy as np
from vibeweights.depth11aq import Reflect,dream
from vibeweights.agency11aq import Depth
from vibeweights.autonomy11an import digest,encode,require


def emit(tag,**record):
    line = 'PT11AQ '+tag+' '+encode(record)
    require(len(line)<7400,'large row')
    print(line,flush=True)


def batches(n,seed,rounds):
    rng = np.random.default_rng([seed,311])
    return [rng.choice(n,min(n,32),replace=False) for _ in range(rounds)]


def train(model,x,y,steps,plain=False,resume=False):
    for j,ids in enumerate(steps):
        if resume and j==len(steps)//2:
            model = Reflect.load(json.loads(encode(model.save())))
        model.learn(x[ids],y[ids],1 if plain else 1+j%4)
    return model


def fresh(model):
    # No teacher gradients or Adam history leak into the dream.
    other = model.copy()
    other.step = 0
    for a in list(other.m.values())+list(other.v.values()):
        a.fill(0.)
    return other


def err(a,b):
    return float(np.mean((a-b)**2))


def calibrate(net,x,y):
    pred = net.paths(x,4)
    cost = .01*err(net.paths(x,1)[:,0],y)
    depth = Depth(cost).fit(pred,y)
    fixed = min(range(1,5),key=lambda j:err(net.paths(x,j)[:,-1],y)+cost*(j-1))
    return Depth.load(json.loads(encode(depth.save()))),fixed


def lines(start,x,y,seed):
    steps = batches(len(y),seed,320)
    current = train(start.copy(),x,y,steps)
    require(current.save()==train(start.copy(),x,y,steps,resume=True).save(),'training restart')
    single = train(start.copy(),x,y,steps,True)
    # 800 shared transitions plus 240 fast auxiliary ones in mixed training.
    longer = train(single.copy(),x,y,batches(len(y),seed,1040)[320:],True)
    constant = start.copy()
    constant.gated = False
    train(constant,x,y,steps)
    frozen = digest(current.save())
    nap = batches(len(y),seed+19,120)
    student,broken,review = [fresh(current) for _ in range(3)]
    dream(student,current,x,nap)
    dream(broken,current,x,nap,'shuffled')
    for j,ids in enumerate(nap):
        review.learn(x[ids],y[ids],1+j%3,lr=.00045,fast_weight=0.)
    require(digest(current.save())==frozen,'anchor changed')
    return dict(mixed=current,single=single,visits=longer,constant=constant,
                sleep=student,shuffled=broken,review=review)


def fixed_reader(x,y,q):
    mu,avg = x.mean(0),y.mean(0)
    z = (x-mu)/np.sqrt(x.shape[1])
    rhs = (q-mu)/np.sqrt(x.shape[1])
    if len(x)>x.shape[1]:
        weights = np.linalg.solve(z.T@z+.01*np.eye(x.shape[1]),z.T@(y-avg))
    else:
        weights = z.T@np.linalg.solve(z@z.T+.01*np.eye(len(x)),y-avg)
    return rhs@weights+avg


def report(seed,media,start,parts,source=None,old=None,return_only=False):
    x,y,last,log = parts['train']
    dx,dy,_,dl = parts['dev']
    models = lines(start,x,y,seed)
    net = models['mixed']
    controller,fixed = calibrate(net,dx,dy)
    state = digest(net.save())
    student = digest(models['sleep'].save())
    if return_only:
        return models,controller,fixed
    q,t,prior,ml = parts['test']
    require(len({v[0] for v in log}&{v[0] for v in dl+ml})==0 and
            not {v[0] for v in dl}&{v[0] for v in ml},'shared people')
    paths = net.paths(q,4)
    active,depth = net.adaptive(q,4,controller)
    require(np.array_equal(depth,controller.choose(paths)) and
            np.allclose(paths[np.arange(len(q)),depth-1],active,rtol=0,atol=1e-12),'stopping drift')
    # Exact expected MSE of random row-independent assignment of the same histogram.
    histogram = np.bincount(depth,minlength=5)[1:]
    out = {'original':start.paths(q,1)[:,0],'single':models['single'].paths(q,1)[:,0],
           'visits':models['visits'].paths(q,1)[:,0],'constant':models['constant'].paths(q,4)[:,-1],
           'adaptive':active,'sleep':models['sleep'].paths(q,1)[:,0],
           'sleep4':models['sleep'].paths(q,4)[:,-1],'shuffled':models['shuffled'].paths(q,1)[:,0],
           'review':models['review'].paths(q,1)[:,0],'mean':np.broadcast_to(y.mean(0),t.shape),
           'reader':fixed_reader(x,y,q)}
    if prior is not None:
        out['persist'] = prior
    for i in (1,2,3,4,8):
        out['d'+str(i)] = net.paths(q,i)[:,-1]
    hard = np.array([v[1]==(18 if media=='sensor' else max(w[1] for w in ml)) for v in ml])
    masks = {'all':np.ones(len(t),bool),'transfer':hard,'familiar':~hard}
    if prior is not None:
        threshold = np.quantile(((y-last)**2).mean(1),.75)
        changes = ((t-prior)**2).mean(1)>threshold
        masks.update(change=changes,steady=~changes)
    for who in sorted({v[0] for v in ml}):
        masks['person'+str(who)] = np.array([v[0]==who for v in ml])
    for name,ids in masks.items():
        if not ids.any():
            continue
        scores = {k:err(a[ids],t[ids]) for k,a in out.items()}
        emit('SCORE',seed=seed,media=media,group=name,n=int(ids.sum()),scores=scores)
    # A different final step in a shorter requested budget is not the same prefix.
    prefix = [err(paths[:,j],t) for j in range(4)]
    paired = ((out['d1']-t)**2).mean(1)-((out['d4']-t)**2).mean(1)
    old_scores = {}
    if old is not None:
        ox,oy = old
        for k,m in [('old',start),('mixed',net),('sleep',models['sleep'])]:
            old_scores[k] = err(m.paths(ox,1)[:,0],oy)
    _,_,_,_,tape = net.paths(q,4,True)
    require(digest(net.save())==state and digest(models['sleep'].save())==student,'read changed state')
    emit('RUN',seed=seed,media=media,source=source,examples=[len(m) for m in (log,dl,ml)],
         events=[len({a[2] for a in m}) for m in (log,dl,ml)],
         manifests=[digest(m) for m in (log,dl,ml)],state=state,student=student,
         controller=digest(controller.save()),fixed=fixed,price=controller.cost,steps=histogram.tolist(),
         depth=float(depth.mean()),prefix=prefix,random=float(np.average(prefix,weights=histogram)),
         cheaper=int((paired>0).sum()),old=old_scores,
         gates=[[float(r[2].mean()),float(r[2].std())] for r in tape])
    return models,controller,fixed

