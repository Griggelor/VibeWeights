"""Pay for one randomized route per group in training, then compare fixed policies."""
from collections import Counter
from random import Random
from pathlib import Path
import json
import sys

from vibeweights.assess11fa import encode, pin
from vibeweights.choice11gc import validate
from vibeweights.value11gq import WIDTH, Menu, fit
if __package__:
    from . import horizon11gg as gg
else:
    import horizon11gg as gg

fr = gg.fr
TRAIN = range(880,928)
TEST = range(928,960)
ARMS = ('learned','fixed','fresh','middle','stop','flex','forecast','myopic','fk_fy')


class Session(gg.Work):
    def __init__(self,models,learner,item,stream):
        self.outcomes = Counter()
        self._readback = None
        def received():
            actual = Counter()
            for block in stream:
                if self.phase==2:
                    if type(block) not in (tuple,list):
                        raise ValueError('invalid period')
                    block = tuple(block)
                    actual.update(block)
                yield block
            self.outcomes = actual.copy()
            self._readback = frozenset(actual.items())
        super().__init__(models,learner,item,received())
        self._case = (self.seed,self.profile,self.date,tuple(self.pool))

    def reward(self,position):
        if (type(position) is not int or not 0<=position<len(self.pool)
                or self._case!=(self.seed,self.profile,self.date,self.pool)
                or self.phase!=2 or len(self.orders)!=1 or type(self.outcomes) is not Counter
                or any(type(n) is not int or n<1 for n in self.outcomes.values())
                or self._readback!=frozenset(self.outcomes.items())
                or sum(self.outcomes.values())!=32*(20-self.date)):
            raise ValueError('only one completed training path is eligible')
        self.audit()
        key = self.pool[position].key
        count = self.outcomes[key]
        if not count:
            return 0
        actual = fr.answer(self.late[self.orders[0]].model,key)
        if actual is None:
            return 0
        correct = fr.fa.current(self.seed,self.profile,fr.fa.turn_of(key[1]),key)
        return count*(1 if actual==correct else -4)


def bill(orders):
    return sum(map(gg.fee,orders))


def conduct(work,initial,orders,cap):
    packets = []
    for locked,plan in zip(initial,orders,strict=True):
        paid = sum(validate(w.offers,a,b,cap) for w,a,b in zip(work,locked,plan,strict=True))
        if paid>cap:
            raise ArithmeticError('group exceeded the budget')
        packets.append(tuple(zip(locked,plan,strict=True)))
    for w,choices in zip(work,zip(*packets,strict=True),strict=True):
        w.commit(choices)
    rows = [w.score() for w in work]
    for w in work:
        w.audit()
    reports = []
    for j,(locked,plan) in enumerate(zip(initial,orders,strict=True)):
        totals = list(map(sum,zip(*(r[-1][j] for r in rows),strict=True)))
        if (sum(totals[:3])!=640*len(work) or totals[7]!=bill(plan)
                or totals[11]!=bill(plan)-bill(locked)):
            raise ArithmeticError('inconsistent billing')
        reports.append(totals)
    return reports


def experiment(work,predictor,weights=None,*,rng=None,matched=False):
    if type(matched) is not bool or matched and weights is None or (weights is None)==(rng is None):
        raise ValueError('need either an exploration draw or a frozen head')
    fk = tuple(w.first for w in work)
    early,late = bill(fk),sum(w.left for w in work)
    before = tuple(w.job(False) for w in work)
    first,fixed = gg.schedule(before,early,late)
    initial = (first,)
    if weights is not None:
        myopic,_ = gg.schedule(before,early,late,myopic=True)
        initial = (first,)*(len(ARMS)-2)+(myopic,fk)
        if matched:
            initial += (first,first)
    if any(bill(plan)!=early for plan in initial):
        raise ArithmeticError('wrong first charge')
    for w,orders in zip(work,zip(*initial,strict=True),strict=True):
        w.start(orders,early)
    for w in work:
        w.observe(predictor)
    after = tuple(w.job(False) for w in work)
    menu = Menu.propose(before,after,first,fixed,late)
    if rng is not None:
        arm = rng.randrange(len(menu.plans))
        plan = menu.plans[arm]
        stats, = conduct(work,initial,(plan,),late)
        rewards = tuple(work[q.task].reward(q.index) for q in menu.items)
        executed = tuple(w.orders[0][1] for w in work)
        return [early,late,arm,stats,menu.settle(arm,executed,rewards)]
    neutral = (0,)*WIDTH
    _,now = gg.schedule(after,0,late,fixed=myopic)
    _,old = gg.schedule(tuple(w.job(True) for w in work),0,late,fixed=fk)
    plans = (menu.choose(weights),*menu.plans,menu.choose(neutral),
             menu.choose(neutral,forecast=True),now,old)
    if matched:
        spent = bill(plans[0])-early
        for jobs in (before,after):
            _,other = gg.schedule(jobs,0,spent,fixed=first)
            if bill(other)!=bill(plans[0]):
                raise ArithmeticError('different matched cost')
            plans += (other,)
    stats = conduct(work,initial,plans,late)
    for row,plan in zip(stats,plans,strict=True):
        row.append(sum(a!=b for left,right in zip(plan,fixed,strict=True)
                       for a,b in zip(left,right,strict=True)))
    return [early,late,stats]


def series(models,seeds,weights=None,*,matched=False):
    heads,learner,predictor = models
    for seed in seeds:
        cases = list(gg.gc.cases([seed]))
        Random('GG-groups-'+str(seed)).shuffle(cases)
        groups = []
        for j,n in enumerate(gg.SIZES):
            batch,cases = cases[:n],cases[n:]
            works = tuple(Session(heads,learner,item,gg.gc.traffic(seed,item[1],item[-2]))
                          for item in batch)
            randomized = Random(f'GQ-route-{seed}-{j}') if weights is None else None
            groups.append(experiment(works,predictor,weights,rng=randomized,matched=matched))
        yield [seed,groups]


def run(train=TRAIN,test=TEST):
    train,test = gg.gc.starts(train,TRAIN),gg.gc.starts(test,TEST)
    models = fr.fit.load(),gg.gc.load()[0],gg.gc.fy.load()[0]
    lessons = list(series(models,train))
    weights = fit(tuple(s for _,groups in lessons for group in groups for s in group[-1]))
    rows = list(series(models,test,weights))
    scores = [[dict(zip(ARMS,r[-1],strict=True)) for r in groups] for _,groups in rows]
    return dict(schema='vw-change-1',published=0,arms=ARMS,fields=fr.FIELDS+('edits',),
                forecast=gg.gc.fy.DIGEST,source=fr.fit.DIGEST,base=gg.gc.DIGEST,
                lessons=lessons,weights=weights,rows=rows,comparison=gg.gc.compare(scores,ARMS[0],ARMS))


PIN = 'a336264376e3d3b938c236c29f15040e325ff94c06be310135af7bb926aa00f8'
REPEAT = range(960,1000)


def confirm(test=REPEAT):
    test = gg.gc.starts(test,REPEAT)
    raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/selection11gp/value11gq.json').read_bytes()
    if pin(raw)!=PIN:
        raise ValueError('unexpected instruction')
    weights = tuple(json.loads(raw)['weights'])
    models = fr.fit.load(),gg.gc.load()[0],gg.gc.fy.load()[0]
    arms = ARMS+('same_before','same_after')
    rows = list(series(models,test,weights,matched=True))
    scores = [[dict(zip(arms,r[-1],strict=True)) for r in groups] for _,groups in rows]
    return dict(schema='vw-change-repeat-1',published=0,source=PIN,weights=weights,arms=arms,
                fields=fr.FIELDS+('edits',),rows=rows,comparison=gg.gc.compare(scores,arms[0],arms))


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--repeat']):
        raise SystemExit('optional --repeat')
    print(encode(confirm() if sys.argv[1:] else run()).decode())
