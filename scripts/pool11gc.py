"""Simultaneous workspaces. A paid question in one displaces a real option in the other."""
from collections import Counter
from random import Random
import sys

from vibeweights.assess11fa import PRICE, encode, pin
from vibeweights.choice11gc import pool, validate
from vibeweights.demand11fr import finish
if __package__:
    from . import choice11gc as gc
else:
    import choice11gc as gc

fr = gc.fr
STARTS = range(784,816)
WAYS = ('learn_count','learn_fy','old_count','old_fy')
ARMS = tuple(w+tag for w in WAYS for tag in ('','_fixed'))+('list',)


class Work:
    """The host keeps two separate identities even when a cue has the same spelling."""
    def __init__(self,models,args,stream):
        seed,self.index,g,p,parent,state,self.kind,self.arrival = args
        offers,topics,window,first,left,plan,n = gc.setup(models,seed,p,parent,state)
        self.offers,self.topics,self.first,self.left,self.plan,self.n = offers,topics,first,left,plan,n
        self.window,self.parent = window,parent
        self.seed,self.profile = seed,p
        self.stream = iter(stream)
        self.pool = tuple(o.case for o in offers)
        self.used = sum(map(PRICE.get,first))
        self.known = {}
        def request(c,a):
            r = fr.fa.request(seed,g,p,parent,c,a)
            if self.known.setdefault((c.key,a),r)!=r:
                raise ArithmeticError('different paid answer')
            return r
        self.contact = request
        self.initial = fr.Branch(parent,self.pool,self.used,self.contact)
        self.initial.buy(first)
        self.prefix = Counter()
        for _ in range(self.arrival):
            block = gc.read(self.stream)
            gc.demand(window,block)
            self.prefix.update(block)
        self.tasks_ready = False
        self.committed = False

    def tasks(self,learner,predictor):
        if self.committed or self.tasks_ready:
            raise ValueError('repeated planning')
        self.tasks_ready = True
        counted = self.window.monitor.estimate(count=True)
        forecast = predictor.estimate(self.window)
        learned = learner.adjust(self.offers,self.n)
        return tuple((o,self.topics,d,self.first,self.left,(20-self.arrival)*32/fr.ep.TURNS)
                     for o in (learned,self.offers) for d in (counted,forecast))

    def commit(self,choices,shared):
        if self.committed or not self.tasks_ready or set(choices)!=set(ARMS) or choices['list']!=self.plan:
            raise ValueError('invalid plan set')
        self.committed = True
        self.initial.verify()
        models = {self.first:self.initial}
        for actions in choices.values():
            if actions in models:
                continue
            validate(self.offers,self.first,actions,shared)
            calls = dict(gc.fy.prices(self.pool,self.first))
            def ask(c,a):
                if c.key in calls:
                    raise ArithmeticError('repeated billed contact')
                calls[c.key] = a
                return self.contact(c,a)
            # Reuse the initial receipts, never call a paid teacher twice.
            branch = fr.Branch(self.parent,self.pool,self.used+shared,
                               lambda c,a:self.initial.replies[c.key])
            branch.buy(self.first)
            if branch.model.pack()!=self.initial.model.pack():
                raise ArithmeticError('changed initial state')
            branch.contact = ask
            branch.buy(actions)
            if calls!=gc.fy.prices(self.pool,actions):
                raise ArithmeticError('price mismatch')
            models[actions] = branch
        self.models,self.choices = models,choices

    def apply(self):
        if not self.committed or self.stream is None:
            raise ValueError('not ready')
        suffix = Counter(k for _ in range(self.arrival,20) for k in gc.read(self.stream))
        end = object()
        if next(self.stream,end) is not end:
            raise ValueError('extra traffic')
        self.stream = None
        total = self.prefix+suffix
        parent = {k:fr.answer(self.parent,k) for k in total}
        targets = {k:fr.fa.current(self.seed,self.profile,fr.fa.turn_of(k[1]),k) for k in total}
        early = Counter()
        for k,m in self.prefix.items():
            reply = fr.answer(self.initial.model,k)
            early[k,2 if reply is None else int(reply!=targets[k])] += m
        rows = {}
        for actions,branch in self.models.items():
            out = early.copy()
            for k,m in suffix.items():
                reply = fr.answer(branch.model,k)
                out[k,2 if reply is None else int(reply!=targets[k])] += m
            paid = sum(map(PRICE.get,actions))
            rows[actions] = fr.summarize({'x':branch},{'x':out},total,targets,parent,self.pool[:self.n],
                                         paid,{'x':(paid-self.used,int(actions!=self.plan))})['x']
        return [self.index,self.kind,self.arrival,self.used,self.left,[rows[self.choices[a]] for a in ARMS]]


def pair(works,learner,predictor):
    tasks = tuple(work.tasks(learner,predictor) for work in works)
    choices = [dict(list=w.plan) for w in works]
    shared = sum(w.left for w in works)
    for way,inputs in zip(WAYS,zip(*tasks,strict=True),strict=True):
        plans = pool(inputs)
        moved = 0
        for task,actions,row in zip(inputs,plans,choices,strict=True):
            o,t,d,first,left,_ = task
            moved += validate(o,first,actions,shared)
            row[way] = actions
            row[way+'_fixed'] = finish(o,t,d,first,left)
        if moved!=shared:
            raise ArithmeticError('invalid shared price')
    for w,selection in zip(works,choices,strict=True):
        w.commit(selection,shared)
    return [w.apply() for w in works]


def run(seeds=STARTS):
    seeds = gc.starts(seeds,STARTS)
    models,learner,predictor = fr.fit.load(),gc.load()[0],gc.fy.load()[0]
    starts = []
    summaries = []
    for seed in seeds:
        cases = list(gc.cases([seed]))
        Random('GC-pool-'+str(seed)).shuffle(cases)
        pairs,series = [],[]
        for i in range(0,len(cases),2):
            work = tuple(Work(models,item,gc.traffic(seed,item[1],item[-2])) for item in cases[i:i+2])
            records = pair(work,learner,predictor)
            expected = sum(r[3]+r[4] for r in records)
            if any(sum(r[-1][j][7] for r in records)!=expected for j in range(len(ARMS))):
                raise ArithmeticError('different pair charge')
            pairs.append(records)
            series.extend(dict(zip(ARMS,r[-1],strict=True)) for r in records)
        starts.append([seed,pairs])
        summaries.append(series)
    return dict(schema='vw-gc-pool-1',published=0,model=gc.DIGEST,forecast=gc.fy.DIGEST,
                arms=ARMS,fields=fr.FIELDS,starts=starts,comparison=gc.compare(summaries,ARMS[0],ARMS))


if __name__=='__main__':
    if len(sys.argv)!=1:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
