"""One private classroom per receiver. Only integer bids and prices are shared."""
from dataclasses import astuple, replace
from secrets import token_urlsafe
from pathlib import Path
from random import Random
import json
import sys

from vibeweights.assess11fa import encode, pin
from vibeweights.grants11gy import Budget, Rates, order
if __package__:
    from . import inquiry11gs as lab
else:
    import inquiry11gs as lab

gs = lab.gs
ARM = ('local','joint','equal','ratio','frozen','no_check','own','matched','withdrawn')
KINDS = ('skip','one','teach','import','check')
STARTS = range(38000,38512,4)
REFERENCE = '4d024d084c06e70ea02bdba60c470c3ba9715b6d98f275056e112d92e32df9f8'


def load():
    raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/selection11gp/inquiry11gs.json').read_bytes()
    if pin(raw)!=REFERENCE:
        raise ValueError('wrong GS policy')
    return json.loads(raw)['model']


def rate(owner,options):
    return Rates(owner,tuple((p.cost,p.value) for p in options))


class Desk:
    def _identity(self):
        # Only the opaque random name leaves the workshop. The local host
        # binds that name to one exact catalog, demand and lesson history.
        h = self.host
        return pin(encode([self.owner,h.source.revision,h.seed,h.head,h.initial,
                           astuple(self.state),self.model]))

    def __init__(self,state,host,model):
        if state!=host.state:
            raise ValueError('unbound host')
        self.host,self.state,self.model = host,state,model
        self.owner = token_urlsafe(24)
        self._binding = self._identity()
        before = replace(state,demand=(2,2,2,2))
        self.skip,*now = gs.quotes(state,model)
        old = gs.quotes(before,model)[1:]
        if any(replace(p,value=q.value)!=q for p,q in zip(old,now,strict=True)):
            raise ValueError('changed offer identity')
        self.options = tuple(now)
        self.old = rate(self.owner,old)
        self.current = rate(self.owner,now)
        self._issued = self.old,self.current
        self.cache = {}

    def restricted(self,kinds):
        return tuple(j for j,p in enumerate(self.options) if p.kind in kinds)

    def settle(self,budget,ticket):
        if (self.state!=self.host.state or self._identity()!=self._binding
                or (self.skip,*self.options)!=gs.quotes(self.state,self.model)):
            raise ValueError('changed local terms')
        slot = budget.redeem(self.owner,ticket,accepted=self._issued)
        p = self.skip if slot==-1 else self.options[slot]
        if ticket.price!=p.cost:
            raise ArithmeticError('price changed')
        final,imported,lessons = lab.transact(self.host,self.state,self.model,p,self.cache)
        undo = lab.values(list(self.host.head),self.host.initial+lessons)
        recovered = list(final)
        if imported is not None:
            recovered[imported] = undo[imported]
        if tuple(recovered)!=undo:
            raise ArithmeticError('withdrawal changed local learning')
        return [KINDS.index(p.kind),p.index,p.cost,int(imported is not None)],final,undo


def selections(desks,cap):
    old = tuple(d.old for d in desks)
    current = tuple(d.current for d in desks)
    frozen = order(old,cap)
    joint = order(current,cap)
    selected = [(-1,)*len(desks),joint,order(current,cap,rule='equal'),
                order(current,cap,rule='ratio'),frozen]
    for kinds in (('one','teach','import'),('one','teach')):
        indexes = [d.restricted(kinds) for d in desks]
        offers = tuple(Rates(d.owner,tuple(d.current.bids[j] for j in indices))
                       for d,indices in zip(desks,indexes,strict=True))
        selected.append(tuple(-1 if k==-1 else indices[k] for k,indices in
                              zip(order(offers,cap),indexes,strict=True)))
    control = []
    for d,k in zip(desks,joint,strict=True):
        if k==-1:
            control.append(-1)
        else:
            eligible = [j for j in d.restricted(('one','teach')) if d.options[j].cost==d.options[k].cost]
            control.append(max(eligible,key=lambda j:d.options[j].value))
    selected.append(tuple(control))
    return old,current,frozen,selected


def prepare(desks,cap):
    old,current,frozen,slots = selections(desks,cap)
    records = [[] for _ in desks]
    for arm,choices in zip(ARM[:-1],slots,strict=True):
        budget = Budget(old,cap,frozen)
        if arm!='frozen':
            budget.revise(budget.grants,current,choices)
        for i,(d,ticket) in enumerate(zip(desks,budget.grants,strict=True)):
            record,final,undo = d.settle(budget,ticket)
            records[i].append((record,final,undo))
        if budget.close()!=sum(entries[-1][0][2] for entries in records):
            raise ArithmeticError('lost payment')
    for entries in records:
        if entries[1][0][2]!=entries[-1][0][2]:
            raise ArithmeticError('different local price')
        action,_,undo = entries[1]
        entries.append((action.copy(),undo,undo))
    return records


def measure(data):
    summary = {}
    for cap in (4,6):
        trials = [batch for _,limit,batch in data if limit==cap]
        totals = [[sum(r[i][5] for _,r in group) for i in range(len(ARM))] for group in trials]
        costs = [sum(r[i][2] for group in trials for _,r in group) for i in range(len(ARM))]
        scores = list(map(sum,zip(*totals,strict=True)))
        diffs = {}
        for i,a in enumerate(ARM):
            if a in ('joint','withdrawn'):
                continue
            d = [g[1]-g[i] for g in totals]
            diffs[a] = [sum(d),sum(v>0 for v in d),sum(v<0 for v in d)]
        worlds = {w:sum(r[1][5]-r[0][5] for group in trials for name,r in group if name==w)
                  for w in lab.WORLDS}
        passed = min(worlds.values())>=0 and all(d>0 and w>l for d,w,l in diffs.values())
        summary[str(cap)] = dict(right=scores,spent=costs,worlds=worlds,diffs=diffs,passed=passed)
    return summary


def run(starts=STARTS):
    starts = lab.gg.validate(starts,STARTS)
    model = load()
    copies,head = lab.gg.hosts(),lab.gg2()
    before = [lab.gg.fz.protected(h) for h in copies]
    jobs,expected,groups = [],[],[]
    for seed in starts:
        worlds = Random(f'GY-sites-{seed}').sample(lab.WORLDS,4)
        desks = tuple(Desk(*lab.workshop(copies,seed+i,w,head),model) for i,w in enumerate(worlds))
        for cap in (4,6):
            records = prepare(desks,cap)
            group = []
            for name,d,choices in zip(worlds,desks,records,strict=True):
                group.append((name,d.host,[r for r,_,_ in choices]))
                for _,values,_ in choices:
                    job = lab.job(values,d.state.demand)
                    jobs.append(job)
                    expected.append([int(values[lab.WORDS.index(w)]<0) for w in job[2]])
            groups.append((seed,cap,group))
    plans = lab.go.validate(lab.go.isolated(jobs),len(jobs))
    alone = lab.go.validate(lab.go.isolated(jobs[1::len(ARM)]),len(jobs)//len(ARM))
    if plans!=expected or alone!=expected[1::len(ARM)]:
        raise ArithmeticError('wrong isolated head')
    rows = []
    pos = 0
    for seed,cap,group in groups:
        batch = []
        for name,host,choices in group:
            stats = lab.evaluate(host,plans[pos:pos+len(ARM)])
            pos += len(ARM)
            batch.append([name,[p+r for p,r in zip(choices,stats,strict=True)]])
        rows.append([seed,cap,batch])
    if pos!=len(jobs) or before!=[lab.gg.fz.protected(h) for h in copies]:
        raise ArithmeticError('changed host or incomplete replay')
    summary = measure(rows)
    return dict(schema='vw-grants-1',published=0,model=REFERENCE,arms=ARM,kinds=KINDS,
                fields=['kind','index','price','import','choices','right','changed','gained','lost'],
                rows=rows,replay=pin(encode(plans)),summary=summary,
                passed=all(v['passed'] for v in summary.values()))


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
