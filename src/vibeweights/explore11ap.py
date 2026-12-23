"""Private continuous exploration. No person, activity or test information."""
from copy import deepcopy
import numpy as np
from .experts11ap import Experts
from .autonomy11an import digest, require

# One common target coordinate system for all pupil histories and controls.
PROJECTION = np.random.default_rng(116703).normal(size=(512,32))/np.sqrt(512)


def senses(net, rows):
    """Pure batch encoding. The chooser never sees this cache or its targets."""
    require(rows.ndim==4 and rows.shape[1:]==(2,5,512),'invalid episode shape')
    # Both arm sensors use the arm route, legs the leg route. Torso uses the arm route.
    x = np.stack([net.forward(c,rows[:,0,j])[0] for j,c in enumerate((1,1,1,2,2))],1)
    return x, np.tanh(rows @ PROJECTION)


def parse(key):
    left,right = key.split('>')
    sources = tuple(map(int,left))
    lag,to = map(int,right)
    require(bool(left) and tuple(sorted(set(sources)))==sources and max(sources)<5
            and lag in (0,1) and to<5 and (lag or to not in sources),'leaking goal')
    return sources,lag,to


def query(x,key):
    src,_,_ = parse(key)
    return x[...,list(src),:].reshape(*x.shape[:-2],-1)


def answer(y,key):
    _,lag,to = parse(key)
    return y[...,lag,to,:]


def propose(rng):
    # Construct a masked prediction, not a predefined list of sensor pairs.
    to = int(rng.integers(5))
    lag = int(rng.integers(2))
    pool = [i for i in range(5) if i!=to or lag]
    subset = rng.choice(pool,int(rng.integers(1,len(pool)+1)),replace=False)
    return ''.join(map(str,sorted(subset)))+'>'+str(lag)+str(to)


class Explorer:
    """Choice state is separable from expert weights and episodic records."""
    def __init__(self,seed,origin,policy=None):
        self.seed,self.origin = seed,origin
        self.experts = Experts(seed)
        self.policy = {} if policy is None else deepcopy(policy)
        self.rows = []
        self.means = {}
        self.open = {}

    def save(self):
        return deepcopy(dict(origin=self.origin,experts=self.experts.save(),policy=self.policy,
                             rows=self.rows,means=self.means,open=self.open))

    @classmethod
    def load(cls,state,origin):
        require(state['origin']==origin,'wrong parent')
        obj = cls(state['experts']['seed'],origin,state['policy'])
        obj.experts = Experts.load(state['experts'])
        for name in ('rows','means','open'):
            setattr(obj,name,deepcopy(state[name]))
        return obj

    def choose(self,t):
        rng = np.random.default_rng([self.seed,t,1167])
        if not self.policy or rng.random()<.028:
            self.policy.setdefault(propose(rng),[0,0.,0.])
        # Future utility estimated only from past, pre-update prediction residuals.
        options = [(float(.065*rng.gumbel()),'pass','')]
        for goal,(n,benefit,trend) in sorted(self.policy.items()):
            value = benefit+.4*trend
            options.append((float(value+.095*rng.gumbel()),'ask',goal))
            if goal in self.means:
                options.append((float(benefit-.12+.08*rng.gumbel()),'show',goal))
        _,action,key = max(options)
        return action,key

    def step(self,cache,remove=False):
        t = len(self.rows)
        action,key = ('removed','') if remove else self.choose(t)
        row = dict(t=t,action=action,key=key)
        if key:
            x = query(cache[0][t],key)
            predicted = self.experts.predict(key,x)
            row['forecast'] = digest(predicted.tolist())
            if action=='show':
                # Unprompted forecast retained for later scoring, no answer revealed.
                self.open.setdefault(key,[]).append(t)
            else:
                y = answer(cache[1][t],key)
                n,avg = self.means.get(key,[0,np.zeros(32)])
                avg = np.asarray(avg)
                loss = float(np.mean((predicted-y)**2))
                null = float(np.mean((avg-y)**2))
                reward = float(np.tanh((null-loss)/(.05+null)))
                count,old,trend = self.policy[key]
                self.policy[key] = [count+1,.89*old+.11*reward,.85*trend+.15*(reward-old)]
                self.means[key] = [n+1,(avg+(y-avg)/(n+1)).tolist()]
                row.update(error=loss,null=null,observed=digest(y.tolist()))
                self.experts.learn(key,x,y)
        self.rows.append(row)
        return row


def replay(seed,cache,rows,mode='live'):
    experts = Experts(seed)
    for row in rows:
        if row['action']=='ask':
            k,t = row['key'],row['t']
            experts.learn(k,query(cache[0][t],k),answer(cache[1][t],k),mode)
    return experts


def counts(rows):
    by_key = {}
    for r in rows:
        if r['key']:
            a = by_key.setdefault(r['key'],[0,0])
            a[int(r['action']=='show')] += 1
    return by_key

