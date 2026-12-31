"""Measure learned composition on new coordinates, without dimensional padding."""
from random import Random
import sys

from vibeweights import compose11io as io
from vibeweights.choice11ht import fuse,project
from vibeweights.specialists11gh import dot,normalized,pin,wire

if __package__:
    from . import effort11hy as lab
else:
    import effort11hy as lab

ht,W = lab.ht,lab.W
TRAIN = range(25388,25708)
EXAM = range(25708,25964)
ARMS = ('gp2','project','bank','mean','own','io','ip','iq','removed')
WORLDS = lab.WORLDS


def inputs(seed,width,w):
    # A single random permutation partitions all slots of this activity.
    return tuple(tuple(1 if i>>j&1 else -1 for j in range(width))
                 for i in Random(f'io-x-{seed}-{w}').sample(range(1<<width),192))


def rules(seed,width,w):
    rng = Random(f'io-rules-{seed}-{w}')
    def draw():
        return tuple(rng.choice((-1,1))*(rng.randint(1,7) if width==9 else
                                       rng.choice((1,1,1,2,4,8,16))) for _ in range(width))
    a,b,c = draw(),draw(),draw()
    if any(v==u or v==tuple(-z for z in u) for v,u in ((a,b),(a,c),(b,c))):
        raise ArithmeticError('degenerate rule')
    return a,b,c


def signed(features,goal):
    return tuple((x,-1 if dot(x,goal)<0 else 1) for x in features)


def task(seed,width,w,foreign):
    world = WORLDS[seed%8]
    altered = w in Random(f'io-pair-{seed}').sample(W,2)
    wrong = foreign and w in Random(f'io-wrong-{seed}').sample(W,2)
    original,novel,unrelated = rules(seed,width,w)
    end = original
    if altered and world in ('abrupt','return'):
        end = tuple(-v for v in original)
    if altered and world in ('novel','gradual','missing'):
        end = novel
    if altered and world=='axis':
        k = Random(f'io-one-{seed}-{w}').randrange(width)
        end = tuple(-v if i==k else v for i,v in enumerate(original))
    xs = inputs(seed,width,w)
    offers = []
    for i,truth in enumerate((unrelated if wrong else original,original)):
        rows = signed(xs[i*64:(i+1)*64],truth)
        offers.append(tuple(sum(x[j]*y for x,y in rows) for j in range(width)))
    initial = signed(xs[128:134],original)
    rare = Random(f'io-rare-{seed}').choice(W)
    n = 4 if w==rare else 12
    ambiguous = Random(f'io-mute-{seed}-{w}').sample(range(n),n//4)
    contacts = []
    for i,x in enumerate(xs[134:134+n]):
        rule = ht.moving(original,end,i,n,world)
        if world=='return' and i>=2*n//3:
            rule = original
        outcome = int(dot(rule,x)<0)
        if i in ambiguous:
            if world=='noise':
                outcome ^= 1
            if world=='missing':
                outcome = None
        contacts.append((x,outcome))
    if world=='return':
        end = original
    return initial,tuple(offers),contacts,end,xs,rare,int(end!=original)


def teach(seed,beta):
    # Balance source faults within each scenario.
    for w in W:
        initial,offers,contacts,end,xs,*_ = task(seed,9,w,bool(seed//8%2))
        student = io.Learner(w,fuse(initial,offers,beta))
        for x,label in contacts:
            ticket = student.issue(x)
            student.finish(ticket,None if label is None else label==ticket.answer)
        matrix = io.columns(student)
        row = student.snapshot().bank
        for x in xs[146:154]:
            action = io.Decision(x,int(dot(row,x)<0))
            success = action.answer==int(dot(end,x)<0)
            yield io.example(matrix,x,action,success)


def follow(w,initial,offers,contacts,beta,fit):
    model = io.Composer(w,initial,offers,beta,fit)
    trace,kept = [],[]
    for x,label in contacts:
        ticket = model.issue(x)
        bit = ticket.decision.answer
        ok = None if label is None else bit==label
        model.settle(ticket,ok)
        kept.append((x,None if ok is None else bit^int(not ok)))
        trace.append(ht.bits((*ticket.votes,bit)))
    return model,trace,kept


def trial(seed,foreign,beta,fit):
    width = 9 if seed<25836 else 23
    plans = [{} for _ in ARMS]
    final,changed,sets,receipts = {},[],{},[]
    for w in W:
        initial,offers,contacts,end,xs,rare,shift = task(seed,width,w,foreign)
        final[w],sets[w] = end,xs[154:]
        changed.append(shift)
        full,trace,kept = follow(w,initial,offers,contacts,beta,fit)
        routes,mass = full.state()
        rebuilt,replayed = full.without(0)
        check,control,_ = follow(w,initial,offers[1:],contacts,beta,fit)
        cut = rebuilt.state(),replayed
        if cut!=(check.state(),control) or (routes,mass)!=full.state():
            raise ArithmeticError('revocation changed retained decisions')
        rows = tuple((x,(-1)**v) for x,v in kept if v is not None)
        gp2 = fuse(initial+rows,offers,beta)
        own = normalized(fuse(initial,(),beta))
        for example in rows:
            own = project(own,example)
        mean = io.average((fuse(initial+rows,(),beta),*offers),(1,1,1))
        values = (gp2,*routes[:2],mean,own,*routes[2:],cut[0][0][-1])
        for plan,value in zip(plans,values,strict=True):
            plan[w] = value
        receipts.append((trace,mass,cut[1],cut[0][1]))
    exam = [(w,x) for w in W for x in sets[w][:6]]
    pools = {w:iter(sets[w][6:]) for w in W}
    exam.extend((w,next(pools[w])) for omit in W for _ in range(6) for w in W if w!=omit)
    if len(set(exam))!=96:
        raise ArithmeticError('overlapping exam')
    heads = [ht.lab.t.Head.build(p) for p in plans]
    answers = [h.solve(exam) for h in heads]
    goals = [int(dot(final[w],x)<0) for w,x in exam]
    masks = [format(ht.bits(a==b for a,b in zip(plan,goals,strict=True)),'024x') for plan in answers]
    rec = (seed,width,foreign,W.index(rare),ht.bits(changed),pin(wire(receipts)),
           masks,len(heads[7].pack()),pin(heads[-1].pack()))
    return rec,ht.gp.lab.job(heads,tuple(exam)),answers


def run(training=TRAIN,tests=EXAM):
    ht.gp.gh.validate(training,TRAIN)
    ht.gp.gh.validate(tests,EXAM)
    beta = ht.lab.coefficients()
    samples = [lesson for seed in training for lesson in teach(seed,beta)]
    fit = io.fit(samples)
    results,checks = [],[]
    for foreign in (False,True):
        jobs,expected = [],[]
        for seed in tests:
            row,job,answers = trial(seed,foreign,beta,fit)
            jobs.append(job)
            expected.append(answers)
            results.append(row)
        actual,mark = ht.gp.lab.restart(jobs)
        if wire(expected)!=wire(actual) or pin(wire(expected))!=mark:
            raise ArithmeticError('standalone mismatch')
        checks.append(mark)
    return dict(schema='vw-compose-1',published=0,beta_gp2=beta,fit=fit,arms=ARMS,
                sample_hash=pin(wire(samples)),rows=results,checks=checks)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
