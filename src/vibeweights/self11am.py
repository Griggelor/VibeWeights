"""Learn consequences of one's own updates. All learning is on private copies."""
import json
import numpy as np
from .course11ai import require
from .course11ak import Pupil
from .lesson11am import rehearse

ACTIONS = ('direct','small','full','ask','skip')
CARDS = ('current','stale','hidden','observed')


class Routes(Pupil):
    def active(self,c):
        return np.flatnonzero(self.owner[c])

    def arrange(self,stage):
        # Equal width, circular shifts. The last two arrangements are unseen.
        starts = ((0,0,32),(32,0,0),(0,32,0),(0,8,24),(12,32,4))[stage]
        self.owner = np.array([(np.arange(96)-i)%96 < 32 for i in starts])

    def overlap(self):
        return self.owner.astype(float) @ self.owner.T/32


class Ledger:
    """An old report is preserved. Withdrawing evidence restores its predecessor."""
    def __init__(self,report):
        self.entries = [dict(t=-1,origin='report',values=report.tolist())]

    def observe(self,t,c,drift):
        require(t>self.entries[-1]['t'],'event order')
        ratio = np.clip(drift/max(drift[c],1e-10),0,1)
        self.entries.append(dict(t=t,origin='measurement',c=c,values=ratio.tolist()))

    def estimate(self,c):
        for event in reversed(self.entries[1:]):
            if event['c']==c:
                return np.array(event['values'])
        return np.array(self.entries[0]['values'][c])

    def conflicts(self,c,tolerance=.25):
        """Locate disagreements without treating a noisy proxy as ground truth."""
        report = np.array(self.entries[0]['values'][c])
        return np.flatnonzero(abs(self.estimate(c)-report)>tolerance).tolist()

    def undo(self):
        require(len(self.entries)>1,'no observation to undo')
        self.entries.pop()

    def save(self):
        return json.dumps(self.entries,allow_nan=False)

    @classmethod
    def load(cls,stream):
        events = json.loads(stream)
        ledger = cls(np.array(events[0]['values']))
        ledger.entries = events
        return ledger


def view(net,data):
    return [net.scores(c,x) for c,(x,_) in enumerate(data)]


def losses(net,data):
    return np.array([net.error(c,item) for c,item in enumerate(data)])


def outcome(before,after,start,end):
    return np.array([[abs(p-q).mean(), b-a, (p.argmax(1)!=q.argmax(1)).mean()]
                     for p,q,a,b in zip(before,after,start,end)])


def context(loss,c,links):
    return np.r_[1,loss,loss[c],np.eye(3)[c],links,loss*links]


def features(loss,c,j,link):
    return link*np.r_[1,loss[c],loss[j],np.eye(3)[c],np.eye(3)[j],link]


def regress(x,y):
    a = np.array(x)
    return np.linalg.solve(a.T@a+.25*np.eye(a.shape[1]),a.T@np.array(y))


def forecast(model,loss,c,links):
    predictions = np.stack([features(loss,c,j,links[j]) @ model for j in range(3)])
    predictions[:,[0,2]] = predictions[:,[0,2]].clip(0,1)
    return predictions


def choose(values):
    require(len(values)==len(ACTIONS) and np.isfinite(values).all(),'invalid values')
    # No update is always worth zero relative to carrying on with the next lesson.
    return ACTIONS[int(np.argmax(values))] if max(values)>0 else 'skip'


def options(net,train,monitor,c,rng):
    # The second alternative recombines difficult examples; no teacher chooses the pair.
    j = (c+1)%3
    x,y = train[j]
    hard = 1-net.scores(j,x)[np.arange(len(y)),y]+.02
    a = rng.choice(len(y),96,p=hard/hard.sum())
    b = np.array([rng.choice(np.flatnonzero((y==y[i])&(np.arange(len(y))!=i))) for i in a])
    f = rng.uniform(.05,.45,(len(a),1))
    tasks = [(c,train[c]),(j,(x[a]+f*(x[b]-x[a]),y[a]))]
    loss = losses(net,monitor)
    return sorted(tasks,key=lambda item:-loss[item[0]])


def branch(net,action,tasks,monitor,query,seed):
    require(action in ACTIONS,'invalid action')
    saved = net.save()
    pupil = Routes.load(saved)
    trials = {'small':1,'full':4}.get(action,0)
    cost = 0
    best = 0
    if trials:
        estimates = []
        for c,data in tasks:
            copy = Routes.load(saved)
            rehearse(copy,[data if k==c else None for k in range(3)],
                     [c]*trials,np.random.default_rng([seed,c,1]))
            estimates.append(losses(copy,monitor).mean())
            cost += trials
        best = int(np.argmin(estimates))
    if action=='ask':
        # The oracle releases only two new answers for each candidate.
        errors = []
        for c,_ in tasks:
            answers = query(c)
            require(len(answers[1])==2,'wrong reply count')
            errors.append(pupil.error(c,answers))
            cost += 2
        best = int(np.argmax(errors))
    steps = 0 if action=='skip' else 16-cost
    c,data = tasks[best]
    rehearse(pupil,[data if k==c else None for k in range(3)],
             [c]*steps,np.random.default_rng([seed,c,2]))
    return pupil,dict(probes=2*trials,answers=cost-2*trials,steps=steps,
                      target=c if steps else None)


def episode(net,train,monitor,query,tasks,c,key,action):
    pupil,cost = branch(net,action,tasks,monitor,query,key)
    # Identical later lesson on the third subject for all possible decisions.
    rehearse(pupil,train,[(c+2)%3]*4,np.random.default_rng([key,3]))
    return pupil,cost
