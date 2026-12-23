"""Adaptive inquiry and paired interventions, isolated from the exam reader."""
import json
import numpy as np
from .autonomy11an import Evidence, Routes, encode, digest, require, question, rehearse

MODES = ('free','solo','accuracy','cycle','weak')
WIDTH = 16


def evaluate(net,data):
    """Per domain: log loss, error, and confident errors as fractions of all cases."""
    out = []
    for c,(x,y) in enumerate(data):
        p = net.scores(c,x)
        wrong = p.argmax(1)!=y
        out.append([-np.log(p[np.arange(len(y)),y].clip(1e-12)).mean(),
                    wrong.mean(),(wrong & (p.max(1)>=.90)).mean()])
    return np.array(out)


def gain(before,after):
    change = before-after
    return np.array([change[:,0].mean(),change[:,1].mean(),change[:,2].mean()])


def transform(x,y,ids,net,c,recipe,rng):
    """A small neural residual over feature coordinates. Synthetic inputs are ephemeral."""
    left = x[ids]
    right = np.empty_like(left)
    for k in np.unique(y[ids]):
        mask = y[ids]==k
        pool = np.flatnonzero(y==k)
        right[mask] = x[rng.choice(pool,int(mask.sum()))]
    p = net.scores(c,left)
    doubt = 1-p[np.arange(len(ids)),y[ids]]
    # Shared nonlinear function of a coordinate and the pupil's own prediction error.
    # No externally specified mixture template or choice among PT11AN opcodes.
    z = np.zeros_like(left)
    for a,b,d,bias,w in recipe:
        z += w*(np.tanh(a*left+b*right+(bias+d*doubt)[:,None])
                -np.tanh((bias+d*doubt)[:,None]))
    return left+.35*np.tanh(z)


class Policy:
    """The portable state contains policy statistics and an evolvable neural generator."""
    def __init__(self,prior=None):
        self.gram = .5*np.eye(WIDTH)
        self.rhs = np.zeros((WIDTH,4))
        self.recipe = np.array([[.2,.7,-.1,0.,.3],[-.6,.1,.2,.1,.25]])
        if prior is not None:
            require(set(prior)=={'gram','rhs','recipe'},'only transferable fields')
            for k,v in prior.items():
                setattr(self,k,np.array(v,float))
            require(self.gram.shape==(WIDTH,WIDTH) and self.rhs.shape==(WIDTH,4) and
                    self.recipe.ndim==2 and self.recipe.shape[1]==5 and len(self.recipe)>0 and
                    all(np.isfinite(v).all() for v in vars(self).values()),'invalid policy')

    def save(self):
        return {k:v.tolist() for k,v in vars(self).items()}

    def propose(self,rng):
        x = self.recipe.copy()
        p = rng.random()
        if p<.2:
            return np.vstack([x,rng.normal(0,.35,5)])
        if p<.35 and len(x)>1:
            return np.delete(x,rng.integers(len(x)),axis=0)
        x[rng.integers(len(x))] += rng.normal(0,.25,5)
        return x

    def choose(self,stats,ages,drift,shock,sizes,available,rng,mode):
        actions,features = [],[]
        for c in range(3):
            loss,error,confident = stats[c]
            for ask in (0,1):
                if ask and available[c]<4:
                    continue
                for generate in (0,1):
                    for check in (0,1):
                        if check and mode=='solo':
                            continue
                        stale = ages[c]/(12+ages[c])
                        features.append([1,loss,error,confident,loss-stats[:,0].mean(),
                                         stale,drift[c],shock[c],sizes[c]/384,ask,
                                         ask*error,generate,generate*loss,check,
                                         check*stale,check*shock[c]])
                        actions.append((c,ask,generate,check))
        x = np.asarray(features)
        inv = np.linalg.inv(self.gram)
        pred = x @ (inv @ self.rhs)
        spread = np.sqrt(np.maximum(0,(x @ inv*x).sum(1)))
        merit = pred[:,0]+.12*spread+.055*rng.gumbel(size=len(x))
        winner = int(merit.argmax())
        c,ask,generate,check = actions[winner]
        if mode in ('cycle','weak'):
            # Filled by the caller, which knows the schedule.
            raise ValueError('fixed controls are external')
        alternatives = [i for i,a in enumerate(actions) if a[0]!=c or a[1:]!=(ask,generate,check)]
        second = max(alternatives,key=lambda i:merit[i])
        # The follow-up may be on the very same subject.
        follow = actions[second][0]
        if check:
            options = ['omit']+(['question'] if ask else [])+(['generator'] if generate else [])
            # Choose which hypothesis to test by the model's uncertainty about its alternative.
            candidates = [(i,a) for i,a in enumerate(actions) if a[0]==c and not a[3]]
            def priority(name):
                if name=='omit':
                    return float(shock[c]+.15*spread[winner])
                target = (c,0 if name=='question' else ask,0 if name=='generator' else generate,0)
                idx = next(i for i,a in candidates if a==target)
                return float(.18*spread[idx]+.08*rng.gumbel())
            challenge = max(options,key=priority)
        else:
            challenge = 'none'
        return (c,ask,generate,follow,challenge),x[winner],pred[winner]

    def learn(self,row,credit,actual):
        self.gram += np.outer(row,row)
        self.rhs += np.outer(row,np.r_[credit,actual])


def focal(net,c,bank,recipe,steps,key,added=0):
    x,y = bank[c]
    rng = np.random.default_rng(key)
    for i in range(steps):
        ids = rng.choice(len(y)-added,24,replace=False)
        if i==0 and added:
            ids[-added:] = np.arange(len(y)-added,len(y))
        batch = x[ids] if recipe is None else transform(x,y,ids,net,c,recipe,rng)
        net.update(c,batch,y[ids])


class Pupil:
    def __init__(self,seed,train,mode='free',prior=None,exclude=(),body=None,stream=None):
        require(mode in MODES,'unknown mode')
        self.seed = seed
        self.stream = seed if stream is None else stream
        self.mode,self.t = mode,0
        self.net = Routes('private',seed)
        self.net.arrange(3)
        if body is not None:
            require(body.shape==self.net.p[:,:513].shape,'wrong hidden state')
            self.net.p[:,:513] = body
        self.policy = Policy(prior)
        self.known = Evidence(train,exclude)
        self.age = np.zeros(3)
        self.drift = np.zeros(3)
        self.shock = np.zeros(3)
        rehearse(self.net,self.known.bank(),list(range(3))*32,np.random.default_rng(self.stream))

    def save(self):
        state = dict(seed=self.seed,stream=self.stream,t=self.t,mode=self.mode,method=self.policy.save(),
                     ids=self.known.ids,pool=[sorted(v) for v in self.known.unseen],
                     age=self.age.tolist(),drift=self.drift.tolist(),shock=self.shock.tolist())
        return self.net.save(),encode(state)

    @classmethod
    def load(cls,state,train):
        raw,meta = state
        data = json.loads(meta)
        obj = cls.__new__(cls)
        obj.net = Routes.load(raw)
        obj.policy = Policy(data['method'])
        obj.known = Evidence(train)
        obj.known.ids = data['ids']
        obj.known.unseen = list(map(set,data['pool']))
        for key in ('age','drift','shock'):
            setattr(obj,key,np.array(data[key]))
        for key in ('seed','stream','mode','t'):
            setattr(obj,key,data[key])
        return obj

    def step(self,monitor,feedback,n):
        t,net,mode = self.t,self.net,self.mode
        def rng(k):
            return np.random.default_rng([self.stream,t,k])
        # Six releases, independent of questions. Unreleased feature vectors stay unseen.
        limit = 96+48*(1+6*t//n)
        available = [sorted(i for i in pool if i<limit) for pool in self.known.unseen]
        stats = evaluate(net,monitor)
        fixed = mode in ('cycle','weak')
        if fixed:
            c = t%3 if mode=='cycle' else int(stats[:,0].argmax())
            ask = int(t%2==0 and len(available[c])>=4)
            generate,follow,check = 0,(c+1)%3,'none'
            predicted = np.zeros(4)
        else:
            choice,row,predicted = self.policy.choose(stats,self.age,self.drift,self.shock,
                list(map(len,self.known.ids)),list(map(len,available)),rng(1),mode)
            c,ask,generate,follow,check = choice
        before = evaluate(net,feedback)
        previous = self.known.bank()
        bought = []
        if ask:
            ids = available[c]
            bought = question(net,c,ids,self.known.x[c][ids],rng(2) if mode=='cycle' else None)
            self.known.confirm(c,bought)
        bank = self.known.bank()
        twin = None if check=='none' else Routes.load(net.save())
        # Both paths pay for two identical continuation steps. An omitted intervention
        # costs no gradient steps on its twin.
        budget = 12-len(bought)
        steps = budget-2 if twin is None else (budget-4)//(1 if check=='omit' else 2)
        probe_cost = 0 if twin is None else 2+(0 if check=='omit' else steps)
        require(steps>=2 and steps+2+len(bought)+probe_cost==12,'invalid cost')
        recipe = self.policy.recipe if generate else None
        if check=='generator':
            recipe = self.policy.propose(rng(3))
        key = [self.stream,t,4]
        focal(net,c,bank,recipe,steps,key,len(bought))
        now = evaluate(net,feedback)
        if twin is not None:
            if check=='question':
                focal(twin,c,previous,recipe,steps,key)
            elif check=='generator':
                focal(twin,c,bank,self.policy.recipe,steps,key,len(bought))
            alternative_now = evaluate(twin,feedback)
            rehearse(twin,previous,[follow]*2,rng(5))
            alternative = evaluate(twin,feedback)
        rehearse(net,previous,[follow]*2,rng(5))
        after = evaluate(net,feedback)
        actual = gain(before,after)
        signal = 1 if mode=='accuracy' else 0
        diff = gain(alternative,after) if twin is not None else actual
        credit = float(np.tanh(20*diff[signal]))
        accepted = check=='generator' and credit>0
        if accepted:
            self.policy.recipe = recipe
        if not fixed:
            self.policy.learn(row,credit,actual)
        self.age += 1
        self.age[c] = 0
        self.drift = .8*self.drift+.2*np.tanh(10*(after-before)[:,0])
        self.shock[c] = .7*self.shock[c]+.3*abs(credit-predicted[0])
        self.t += 1
        return dict(t=t,c=c,f=follow,q=bought,g=generate,k=check,paid=probe_cost,
                    steps=steps+2,adopt=accepted,width=len(self.policy.recipe),
                    prediction=predicted.tolist(),actual=actual.tolist(),credit=credit,
                    early=gain(before,now).tolist(),
                    contrast=gain(alternative_now,now).tolist() if twin is not None else None,
                    delayed=diff.tolist() if twin is not None else None)
