"""Equal allocated neural capacity, paired replay, no feedback from the exams."""
import io
import numpy as np
from .course11ai import require
from .perception11ag import LocalHead

SUBJECTS = ('flower', 'film')
ARMS = ('private', 'shared', 'grow')
BUDGETS = (8, 16, 32, 64, 128)
SLOTS = 96
PARAMS = SLOTS*(513+11)


class Network:
    """One bank. Each row has an input vector, a bias and eleven output weights."""
    fields = ('p','m','v','t','owner','loss')

    def __init__(self, mode, seed):
        require(mode in ARMS, 'bad mode')
        self.mode = mode
        rng = np.random.default_rng(seed)
        self.p = rng.normal(size=(SLOTS,524))
        self.p[:,:512] /= np.sqrt(512)
        self.p[:,512] = 0.
        self.p[:,513:] *= .1
        self.m = np.zeros_like(self.p)
        self.v = np.zeros_like(self.p)
        self.t = np.zeros((SLOTS,1), int)
        self.owner = np.arange(SLOTS)%2
        if mode == 'grow':
            self.owner[48:] = -1
        self.loss = np.zeros(2)

    def save(self):
        buf = io.BytesIO()
        np.savez(buf, mode=self.mode, **{k:getattr(self,k) for k in self.fields})
        return buf.getvalue()

    @classmethod
    def load(cls, data):
        with np.load(io.BytesIO(data), allow_pickle=False) as rec:
            model = cls(str(rec['mode']), 0)
            for k in cls.fields:
                setattr(model,k,rec[k])
        return model

    def equal(self, other):
        return self.mode == other.mode and all(np.array_equal(getattr(self,k), getattr(other,k))
                                               for k in self.fields)

    def active(self, c):
        return np.arange(SLOTS) if self.mode == 'shared' else np.flatnonzero(self.owner == c)

    def forward(self, c, x):
        weights = self.p[self.active(c)]
        hidden = np.tanh(x @ weights[:,:512].T + weights[:,512])
        logits = hidden @ weights[:,513:]
        scores = np.exp(logits-logits.max(axis=1, keepdims=True))
        return hidden, scores/scores.sum(axis=1, keepdims=True)

    def update(self, c, x, y):
        ids = self.active(c)
        h, score = self.forward(c,x)
        delta = (score-np.eye(11)[y])/len(y)
        back = (delta @ self.p[ids,513:].T)*(1-h*h)
        g = np.column_stack((back.T@x, back.sum(0), h.T@delta))
        self.t[ids] += 1
        self.m[ids] = .9*self.m[ids]+.1*g
        self.v[ids] = .999*self.v[ids]+.001*g*g
        m = self.m[ids]/(1-.9**self.t[ids])
        v = self.v[ids]/(1-.999**self.t[ids])
        self.p[ids] -= .002*m/(np.sqrt(v)+1e-8)

    def allocate(self):
        if self.mode == 'grow':
            free = np.flatnonzero(self.owner < 0)[:4]
            self.owner[free] = self.loss.argmax()
        self.loss[:] = 0


def schedule(seed, train):
    rng = np.random.default_rng(seed)
    plan = {k:[a.tolist() for a in np.array_split(rng.permutation(len(train[k][0])),96)] for k in SUBJECTS}
    require(all(all(steps) for steps in plan.values()), 'not enough evidence')
    return plan


def train_course(mode, seed, data, plan, test=None, restart=False):
    net = Network(mode, seed)
    memory = [[],[]]
    steps = exposures = checked = 0
    curve, sizes = [], []
    for j in range(96):
        for c,k in enumerate(SUBJECTS):
            x,y = data[k]
            batch = plan[k][j]
            other = 1-c
            watch = test is not None and mode != 'shared' and bool(memory[other])
            if watch:
                obs = test[SUBJECTS[other]][0]
                before = net.forward(other,obs)[1]
            if batch:
                pre = net.forward(c,x[batch])[1]
                target = pre[np.arange(len(batch)),y[batch]]
                net.loss[c] += -np.log(np.maximum(1e-12,target)).mean()/np.log((5,11)[c])
                memory[c].extend(batch)
                rng = np.random.default_rng([seed,c,j])
                for _ in range(8):
                    selected = rng.choice(memory[c],min(64,len(memory[c])),replace=False)
                    net.update(c,x[selected],y[selected])
                    exposures += len(selected)
                    steps += 1
            if watch:
                require(np.array_equal(before,net.forward(other,obs)[1]), 'inactive responses changed')
                checked += len(obs)
        if (j+1)%7 == 0 and j < 84:
            net.allocate()
            sizes.append(len(net.active(0)))
        if restart and j == 47:
            # At a lesson boundary replay sampling is stateless (seed, subject, round).
            import json
            restored = Network.load(net.save())
            require(net.equal(restored), 'restart drift')
            net = restored
            memory = json.loads(json.dumps(memory))
        if test is not None and j+1 in (1,12,24,48,72,96):
            counts = []
            for c,k in enumerate(SUBJECTS):
                x,y = test[k]
                pred = net.forward(c,x)[1][:,:(5,11)[c]].argmax(1)
                counts.append(int((pred==y).sum()))
            curve.append(counts)
    return net, dict(steps=steps, exposures=exposures, checked=checked, curve=curve,
                     photo_units=sizes, slots=int(net.p.size))


def pairs(y, z, mixed, n, seed):
    """Teacher creates disjoint train/exam banks. Each prefix is class-balanced."""
    rng = np.random.default_rng(seed)
    if mixed:
        a = np.isin(y, [0,2,3])
        b = np.isin(z, [0,2,4,7,10])
        match = a[:,None] == b[None,:]
        valid = np.ones_like(match)
    else:
        match = y[:,None] == z[None,:]
        valid = np.triu(np.ones_like(match), 1)
    groups = []
    for label in (False,True):
        options = np.argwhere(valid & (match == label))
        require(len(options) >= n//2, 'insufficient distinct pairs')
        groups.append(options[rng.permutation(len(options))[:n//2]])
    idx = np.stack(groups,axis=1).reshape(n,2)
    return idx[:,0], idx[:,1], np.arange(n)%2


def probe(seed, cal, test, learners):
    result = {}
    for family,(a,b) in enumerate(((0,0),(1,1),(0,1))):
        left,right = SUBJECTS[a],SUBJECTS[b]
        name = left+'_'+right
        def observations(source,n,salt):
            (x,y),(v,z) = source[left],source[right]
            i,j,labels = pairs(y,z,a!=b,n,[seed,family,salt])
            values = {}
            for mode,model in learners.items():
                u,w = (model.forward(a,x)[1],model.forward(b,v)[1]) if model else (x,v)
                # Same fixed pair map in each representation, including raw.
                values[mode] = np.hstack((abs(u[i]-w[j]),u[i]*w[j],u[i]+w[j]))
            return values, labels
        train, answers = observations(cal,128,0)
        exam, truth = observations(test,256,1)
        result[name] = {}
        for k,x in train.items():
            hits = []
            for n in BUDGETS:
                reader = LocalHead().fit(x[:n],np.eye(2)[answers[:n]])
                pred = reader.scores(exam[k]).argmax(1)
                hits.append(int((pred==truth).sum()))
            result[name][k] = hits
    return result
