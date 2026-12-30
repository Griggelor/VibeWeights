"""Blind comparison of activity-wise prequential evidence under drift."""
from random import Random
import sys

from vibeweights.anticipate11hx import shortcut
from vibeweights.choice11ht import Activity, Selector, mixture
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import shift11hl as hl
else:
    import shift11hl as hl

lab, gp, WORDS = hl.lab, hl.gp, hl.W
SEEDS = range(25056,25152)
WORLDS = ('stable','abrupt','gradual')
NAMES = ('gp2','local','grid','grid_hl','wide','wide_hl','short','inverse','project',
         'mean','without_project','learned')


def prepare(seed,family):
    data = hl.make(seed,family)
    market = lab.packets(seed,'aligned',data)
    state, lessons, _ = lab.course(data,lab.begin(data,market),lab.history(data),market,True,'margin')
    state = gp.teach(state,data[5])
    before = lab.extend(lessons,data[5])
    given = lab.sources(state)
    if state.costs != (0,18,8,0):
        raise ArithmeticError('different bill')
    fresh = lab.fresh(data[0])
    contacts = {}
    rare = min(data[3],key=data[3].get)
    for w in WORDS:
        Random(f'ht-{seed}-{w}').shuffle(fresh[w])
        contacts[w] = tuple(fresh[w][:4 if w==rare else 12])
        if set(contacts[w]).intersection(x for x,_ in before[w]):
            raise ArithmeticError('reused local teaching')
    exam = data[-1]
    if (len(set(exam))!=96 or any(x in contacts[w] or x in dict(before[w]) for w,x in exam)
            or any(gp.gh.pattern(i) in contacts[w] for w in WORDS for i in data[0][w])):
        raise ArithmeticError('overlap between phases')
    return data,state,before,given,rare,contacts


def moving(start,end,j,n,world):
    if world=='gradual':
        return tuple((n-j-1)*a+(j+1)*b for a,b in zip(start,end,strict=True))
    return start if j<n//3 else end


def bits(values):
    return sum(int(v)<<i for i,v in enumerate(values))


def target(seed,family,world,initial):
    if world not in (*WORLDS,'novel'):
        raise ValueError("unknown scenario")
    changed = Random(f'ht-turn-{seed}').sample(WORDS,2) if world!='stable' else []
    final = hl.rules(seed,family,1)
    if world=='abrupt':
        final = {w:tuple(-z for z in initial[w]) for w in WORDS}
    if world in ('gradual','novel'):
        # Reject a null change before presenting any lesson.
        for w in changed:
            phase = 1
            while final[w]==initial[w] or (world=='novel' and
                                            final[w]==tuple(-v for v in initial[w])):
                phase += 1
                final[w] = hl.rules(seed,family,phase)[w]
    return {w:final[w] if w in changed else initial[w] for w in WORDS},changed


def simulate(seed,family,world,prepared,beta,router=None):
    data,state,before,given,rare,contacts = prepared
    end,changed = target(seed,family,world,data[1])
    rows, logs = {}, []
    initial = dict(lab.f.combine(state,beta).weights)
    for w in WORDS:
        model = Activity(before[w],given[w],beta,lab.SPACE,hl.LARGE)
        if model.base!=initial[w]:
            raise ArithmeticError('initial GP2 mismatch')
        control = Selector(model.panel[:-1])
        trace = []
        for j,x in enumerate(contacts[w]):
            # Only the selected action is scored by the host.
            ticket = model.issue(x)
            other = control.issue(model.panel[:-1],x)
            actual = moving(data[1][w],end[w],j,len(contacts[w]),world)
            choice = (ticket.decision.answer if router is None else
                      int(dot(router.compile(model.panel,trace),x)<0))
            success = choice==int(dot(actual,x)<0)
            lesson = model.settle(ticket,(ticket.decision.answer==choice)==success)
            if control.observe(other,(other.decision.answer==choice)==success)!=lesson:
                raise ArithmeticError('feedback mismatch')
            trace.append(bits((*ticket.votes,choice,success)))
        panel = model.panel
        if tuple(p.key for p in panel)!=NAMES[:-3]:
            raise ArithmeticError('changed panel')
        rows[w] = (*[p.row for p in panel],mixture(panel,(1,)*len(panel)),
                   control.compile(panel[:-1]),model.router.compile(panel))
        if router is not None:
            rows[w] += (shortcut(model.base,model.growing,model.lessons),router.compile(panel,trace))
        logs.append([trace,model.router.weights,bits(p.restart for p in panel),
                     model.router.restarts(panel)])
    models = [lab.t.Head.build({w:rows[w][k] for w in WORDS}) for k in range(len(rows[rare]))]
    exam = data[-1]
    goals = [int(dot(end[w],x)<0) for w,x in exam]
    plans = [h.solve(exam) for h in models]
    record = [seed,family,world,WORDS.index(rare),bits(w in changed for w in WORDS),
              logs,[f'{bits(a==b for a,b in zip(plan,goals,strict=True)):024x}' for plan in plans],
              len(models[-1].pack())]
    return record,gp.lab.job(models,exam),plans


def run(seeds=SEEDS):
    gp.gh.validate(seeds,SEEDS)
    return evaluate(seeds)


def evaluate(seeds,router=None):
    beta = lab.coefficients()
    worlds = WORLDS if router is None else (*WORLDS,'novel')
    arms = NAMES if router is None else (*NAMES,'shortcut','forecast')
    records, checks = [], []
    for family in hl.FAMILIES:
        jobs, expected = [], []
        for seed in seeds:
            prepared = prepare(seed,family)
            for world in worlds:
                record,job,plans = simulate(seed,family,world,prepared,beta,router)
                records.append(record)
                jobs.append(job)
                expected.append(plans)
        actual,mark = gp.lab.restart(jobs)
        if wire(actual)!=wire(expected) or pin(wire(expected))!=mark:
            raise ArithmeticError('different inference after restart')
        checks.append(mark)
    return dict(schema='vw-choice-1' if router is None else 'vw-anticipate-1',
                published=0,base=lab.BASE,arms=arms,checks=checks,rows=records)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
