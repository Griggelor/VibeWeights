"""One persistent pupil. Exam records and the text reader live outside this module."""
import hashlib
import json
import numpy as np
from .course11ai import require
from .lesson11am import practice, rehearse, recipe
from .self11am import Routes, losses

METHODS = ('live','cycle','weak','matched','immediate','blind')
# Building blocks of an exercise, not an enumeration of possible programmes.
OPS = ('error','doubt','fresh','balance','pair','contrast','centroid','original')
WIDTH = 12 + len(OPS)


def encode(value):
    return json.dumps(value,allow_nan=False,sort_keys=True,separators=(',',':'))


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


class Evidence:
    """Only confirmed observations enter practice. IDs survive censoring and restart."""
    def __init__(self,train,exclude=()):
        self.x = [x for x,y in train]
        self._labels = [y for x,y in train]
        self.ids = [list(range(96)) for _ in train]
        self.unseen = [set(range(96,len(x))) for x in self.x]
        for c,i in exclude:
            require(i in self.unseen[c],'withdraw only later answers')
            self.unseen[c].remove(i)

    def candidates(self,c):
        ids = sorted(self.unseen[c])
        return ids,self.x[c][ids]

    def confirm(self,c,ids):
        require(len(ids) in (0,4) and len(ids)==len(set(ids)) and
                self.unseen[c].issuperset(ids),'invalid purchase')
        self.ids[c].extend(ids)
        self.unseen[c].difference_update(ids)

    def bank(self):
        return [(x[ids],y[ids]) for x,y,ids in zip(self.x,self._labels,self.ids)]


def question(pupil,c,ids,x,random):
    """Cover both uncertainty and disagreement with nearby predicted distributions."""
    if random is not None:
        return random.choice(ids,4,replace=False).tolist()
    p = pupil.scores(c,x)
    merit = 1-p.max(1)
    result = []
    for _ in range(4):
        k = int(merit.argmax())
        result.append(ids[k])
        merit += .16*np.linalg.norm(p-p[k],axis=1)
        merit[k] = -np.inf
    return result


def revise(parent,rng):
    code = [list(item) for item in parent]
    if len(code)>1 and rng.random()<.25:
        code.pop(int(rng.integers(len(code))))
    elif code and rng.random()<.35:
        item = code[int(rng.integers(len(code)))]
        item[1] = float(np.clip(item[1]+rng.normal(0,.35),-2,2))
    else:
        code.insert(int(rng.integers(len(code)+1)),[str(rng.choice(OPS)),float(rng.uniform(.25,1.5))])
    return code


def exercise(pupil,c,bank,weights,code,rng,steps):
    """Mutate selection and input transformation, never a stored observation or label."""
    if not code:
        practice(pupil,c,bank,weights,rng,steps)
        return
    x,y = bank
    hidden,out = recipe(weights)
    ids = np.arange(len(y))
    groups = [ids[y==k] for k in range(6)]
    center = np.stack([x[g].mean(0) for g in groups])
    balance = len(y)/(6*np.bincount(y)[y])
    seen = np.zeros(len(y))
    for _ in range(steps):
        p = pupil.scores(c,x)
        truth = p[ids,y]
        margin = np.diff(np.sort(p)[:,-2:],axis=1).ravel()
        b = np.empty_like(ids)
        for g in groups:
            a = rng.permutation(g)
            b[a] = np.roll(a,1)
        wrong = p.argmax(1)!=y
        features = np.column_stack((np.ones(len(y)),1-truth,1-truth[b],margin,margin[b],
                                    (p*p[b]).sum(1),wrong,wrong[b],
                                    np.tanh(np.mean((x-x[b])**2,axis=1)),1/(1+seen)))
        priority,mix = (np.tanh(features @ hidden) @ out).T
        factors = dict(error=1-truth,doubt=1-margin,fresh=1/(1+seen),balance=balance)
        for name,strength in code:
            if name in factors:
                priority += strength*factors[name]
        take = np.argsort(priority+rng.gumbel(size=len(y)))[-24:]
        left,right = x[take],x[b[take]]
        z = left+.25*(1+np.tanh(mix[take,None]))*(right-left)
        for name,strength in code:
            u = .35*np.tanh(strength)
            if name=='pair':
                z += u*(right-z)
            elif name=='contrast':
                z += u*(z-center[y[take]])
            elif name=='centroid':
                z += u*(center[y[take]]-z)
            elif name=='original':
                z += u*(left-z)
        pupil.update(c,z,y[take])
        seen[take] += 1


class Method:
    """Contextual regression with an expanding repertoire and a delayed return."""
    def __init__(self,record=None):
        self.gram = np.eye(WIDTH)*.5
        self.rhs = np.zeros(WIDTH)
        self.programs = [[]]
        self.uses = [0]
        self.returns = [0.]
        if record is not None:
            require(set(record)=={'gram','rhs','programs','uses','returns'},'unexpected method fields')
            self.gram = np.asarray(record['gram'],float).copy()
            self.rhs = np.asarray(record['rhs'],float).copy()
            self.programs = json.loads(encode(record['programs']))
            self.uses = list(record['uses'])
            self.returns = list(record['returns'])
            require(self.gram.shape==(WIDTH,WIDTH) and self.rhs.shape==(WIDTH,) and
                    len(self.programs)==len(self.uses)==len(self.returns) and
                    self.programs[0]==[] and all(op in OPS and abs(v)<=2
                    for code in self.programs for op,v in code),'bad method')

    def save(self):
        return dict(gram=self.gram.tolist(),rhs=self.rhs.tolist(),programs=self.programs,
                    uses=self.uses,returns=self.returns)

    def propose(self,rng):
        # A soft preference avoids irreversibly discarding past alternatives.
        score = np.array(self.returns)/(2+np.array(self.uses))
        parent = int((score+.25*rng.gumbel(size=len(score))).argmax())
        candidate = revise(self.programs[parent],rng)
        if candidate not in self.programs:
            self.programs.append(candidate)
            self.uses.append(0)
            self.returns.append(0.)
        return self.programs.index(candidate)

    def decide(self,t,loss,gaps,known,available,effects,age,rng):
        proposal = self.propose(rng) if t%3==0 else None
        actions,rows = [],[]
        for c in range(3):
            off = np.delete(effects[c],c)
            for ask in (0,1):
                if ask and available[c]<4:
                    continue
                context = [1,loss[c],loss[c]-loss.mean(),gaps[c],age[c]/12,
                           known[c]/384,ask,ask*loss[c],ask*gaps[c],ask*known[c]/384,
                           10*off.mean(),10*abs(off).max()]
                for j,code in enumerate(self.programs):
                    ops = np.zeros(len(OPS))
                    for op,strength in code:
                        ops[OPS.index(op)] += strength
                    rows.append(context+np.tanh(ops).tolist())
                    actions.append((c,ask,j))
        x = np.asarray(rows)
        inv = np.linalg.inv(self.gram)
        expected = x @ (inv @ self.rhs)
        uncertainty = np.sqrt(np.maximum(0,(x @ inv*x).sum(1)))
        merit = expected+.18*uncertainty+.12*x[:,2]+.03*rng.gumbel(size=len(rows))
        if proposal is not None:
            merit[[a[2]!=proposal for a in actions]] = -np.inf
        idx = int(merit.argmax())
        return actions[idx],x[idx],float(expected[idx])

    def learn(self,row,j,reward):
        self.gram += np.outer(row,row)
        self.rhs += row*reward
        self.returns[j] += reward
        self.uses[j] += 1


class Experience:
    """Persistent state. Recreate randomness from seed, step, and independent streams."""
    def __init__(self,seed,train,weights,kind,prior=None,exclude=()):
        require(kind in METHODS,'unknown strategy')
        self.seed,self.kind,self.t = seed,kind,0
        self.weights = weights
        self.pupil = Routes('private',seed)
        self.pupil.arrange(3)
        self.known = Evidence(train,exclude)
        self.method = Method(prior)
        self.age = np.zeros(3)
        self.last = np.zeros((3,3))
        self.estimate = np.zeros((3,3))
        self.innovations = np.full((3,3),.02)
        self.observed = np.zeros(3,int)
        rehearse(self.pupil,self.known.bank(),list(range(3))*32,np.random.default_rng(seed))

    def save(self):
        meta = {k:getattr(self,k).tolist() for k in ('age','last','estimate','innovations','observed')}
        meta.update(seed=self.seed,t=self.t,kind=self.kind,weights=self.weights,method=self.method.save(),
                    ids=self.known.ids,unseen=[sorted(s) for s in self.known.unseen])
        return self.pupil.save(),encode(meta)

    @classmethod
    def load(cls,state,train):
        raw,meta = state
        data = json.loads(meta)
        obj = cls.__new__(cls)
        obj.pupil = Routes.load(raw)
        obj.method = Method(data.pop('method'))
        obj.known = Evidence(train)
        obj.known.ids = data.pop('ids')
        obj.known.unseen = list(map(set,data.pop('unseen')))
        for k,v in data.items():
            setattr(obj,k,np.array(v) if k in ('age','last','estimate','innovations','observed') else v)
        return obj

    def layout(self,duration):
        # Called by the environment. No stage number or mask enters the choice.
        if self.t==duration//3:
            self.pupil.arrange(4)
        if self.t==2*duration//3:
            self.pupil.owner = np.array([(np.arange(96)-i)%96 < 32 for i in (27,5,21)])

    def step(self,monitor,feedback,forced=None):
        t,kind,net = self.t,self.kind,self.pupil
        def rng(stream):
            return np.random.default_rng([self.seed,t,stream])
        before = losses(net,monitor)
        held = losses(net,feedback)
        sizes = list(map(len,self.known.ids))
        adaptive = kind in ('live','immediate','blind')
        predicted = None
        if adaptive:
            gaps = [1-net.scores(j,x).max(1).mean() for j,(x,_) in enumerate(monitor)]
            estimates = self.estimate if kind!='blind' else np.zeros_like(self.estimate)
            (c,ask,j),row,predicted = self.method.decide(
                t,before,gaps,sizes,list(map(len,self.known.unseen)),estimates,self.age,rng(1))
        elif kind=='matched':
            c,requested = forced
            ask,j = bool(requested),0
        else:
            c = t%3 if kind=='cycle' else int(before.argmax())
            ask,j = t%2==0 and len(self.known.unseen[c])>=4,0
        bought = []
        if ask:
            if kind=='matched':
                bought = requested
            else:
                ids,x = self.known.candidates(c)
                bought = question(net,c,ids,x,rng(2) if kind=='cycle' else None)
            self.known.confirm(c,bought)
        bank = self.known.bank()
        steps = 8-len(bought)
        forecast,previous = self.estimate[c].copy(),self.last[c].copy()
        if kind=='cycle':
            rehearse(net,bank,[c]*steps,rng(3))
        else:
            exercise(net,c,bank[c],self.weights,self.method.programs[j],rng(3),steps)
        immediate = losses(net,feedback)
        delta = losses(net,monitor)-before
        innovation = abs(delta-forecast)
        # A surprise temporarily increases the update rate, including after a hidden switch.
        alpha = np.where(innovation>2*self.innovations[c],.65,.22)
        self.estimate[c] += alpha*(delta-forecast)
        self.innovations[c] += .2*(innovation-self.innovations[c])
        self.last[c] = delta
        self.observed[c] += 1
        self.age += 1
        self.age[c] = 0
        rehearse(net,bank,[(c+1)%3,(c+2)%3]*2,rng(4))
        later = losses(net,feedback)
        def value(end):
            # One own outcome, not the best of hindsight rollouts.
            return float(np.tanh(15*(held-end).mean()))
        if adaptive:
            self.method.learn(row,j,value(immediate if kind=='immediate' else later))
        self.t += 1
        return dict(t=t,c=c,ids=bought,steps=steps,program=j,expected=predicted,
                    now=value(immediate),later=value(later),prior=previous.tolist(),
                    predicted=forecast.tolist(),observed=(immediate-held).tolist(),
                    monitor=delta.tolist(),changes=int((alpha>.5).sum()))
