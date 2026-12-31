"""Blinded transfer. Only this simulator owns the school keys and exam pools."""
import json
from math import sumprod
from pathlib import Path
from random import Random
import sys

from vibeweights import source11is as s
from vibeweights.specialists11gh import pin,wire
from vibeweights.fused11gm import Head
from vibeweights.choice11ht import fuse,project
if __package__:
    from . import compose11io as old
else:
    import compose11io as old

W = old.W
COURSES = range(26008,26264)
MOTION = range(26264,26520)
TEST = range(26520,26584)
LEGACY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/effort11hy/io.json'
ARMS = ('source','fixed','mistakes','drop_first','own','gp2','if','ip','iq','gate_if','mean')
CELLS = tuple((w,dist,scaled) for w in (9,23) for dist in ('flat','tail')
              for scaled in ((False,True) if w==23 else (False,)))


def sign(x,v):
    return int(sumprod(x,v)<0)


def make(seed,w,width,dist,scaled,foreign):
    rng = Random(f'is-truth-{seed}-{w}')
    sizes = range(1,8) if dist=='flat' else (1,1,1,2,4,8,16)
    a,b,c = (tuple(rng.choice((-1,1))*rng.choice(sizes) for _ in range(width)) for _ in range(3))
    if len({v for row in (a,b,c) for v in (row,tuple(-i for i in row))})!=6:
        raise ArithmeticError('degenerate rules')
    rare = Random(f'is-rare-{seed}').choice(W)
    altered = w in Random(f'is-change-{seed}').sample(W,2)
    wrong = Random(f'is-order-{seed}-{w}').randrange(2) if (
        foreign and w in Random(f'is-bad-{seed}').sample(W,2)) else -1
    world = old.WORLDS[seed%8]
    end = a
    if altered and world in ('abrupt','return'):
        end = tuple(-v for v in a)
    if altered and world in ('novel','missing','gradual'):
        end = b
    if altered and world=='axis':
        k = Random(f'is-axis-{seed}-{w}').randrange(width)
        end = tuple(-v if i==k else v for i,v in enumerate(a))
    # Nested sample sizes use identical exams and the same prefixes of source data.
    factor = width if scaled else 9
    m,h,n = (s.rounded(v*factor,9) for v in (64,6,4 if w==rare else 12))
    count = 512 if width==23 else 256
    draw = iter(Random(f'is-slots-{seed}-{w}').sample(range(1<<width),count))
    def take(size):
        return tuple(tuple(2*(i>>j&1)-1 for j in range(width))
                     for i in (next(draw) for _ in range(size)))
    exam,retained,after,probes = take(24),take(6),take(4),take(8)
    initial = old.signed(take(16)[:h],a)
    visits = take(32)[:n]
    missing = Random(f'is-disturb-{seed}-{w}').sample(range(n),n//4)
    contacts = []
    for i,x in enumerate(visits):
        truth = a if world=='return' and i>=2*n//3 else old.ht.moving(a,end,i,n,world)
        label = sign(x,truth)
        if i in missing and world=='noise':
            label ^= 1
        if i in missing and world=='missing':
            label = None
        contacts.append((x,label))
    if world=='return':
        end = a
    sources = []
    for i,key in enumerate(('a','b')):
        data = old.signed(take(164 if width==23 else 64)[:m],c if i==wrong else a)
        sources.append((key,tuple(sum(y*v for y,v in zip(
            (label for _,label in data),col,strict=True)) for col in zip(*(x for x,_ in data),strict=True))))
    return initial,tuple(sources),tuple(contacts),a,end,wrong,rare,exam,retained,after,probes


def receive(w,initial,sources,visits):
    agent = s.Receiver(w,initial,sources)
    log = []
    for x,label in visits:
        t = agent.issue(x)
        log.append(old.ht.bits((t.chosen.answer,*t.votes,*t.omitted)))
        agent.settle(t,None if label is None else label==t.chosen.answer)
    return agent,log


def lesson(seed,w,gates=None):
    item = make(seed,w,9,'flat',False,bool(seed//8%2))
    initial,sources,contacts,a,end,*_,probes = item
    receiver,_ = receive(w,initial,sources,contacts)
    evidence = receiver.evidence()
    if gates is not None:
        chosen = evidence.design(evidence.credits(gates))
        control = evidence.design((1000,1000))
        pairs = tuple(tuple(zip(*matrix,strict=True)) for matrix in (chosen,control))
    for x in probes:
        vote = receiver.ballot(x)
        if gates is None:
            ok = vote.chosen.answer==sign(x,a)
            label = vote.chosen.answer ^ int(not ok)
            for features,bit,other in zip(evidence.features,vote.votes,vote.omitted,strict=True):
                yield features,1000*(1 if bit==label else -1)+500*(int(ok)-int(other==label))
        else:
            features = tuple(tuple(sumprod(col,x) for col in design) for design in pairs)
            y = vote.chosen.observe(vote.chosen.answer==sign(x,end))[1]
            yield features,1000*y


def calibrate(courses=COURSES,motion=MOTION):
    source = [ex for i in courses for w in W for ex in lesson(i,w)]
    gates = s.fit(source,s.CAL)
    records = [ex for i in motion for w in W for ex in lesson(i,w,gates)]
    first,control = (s.fit(((x[j],y) for x,y in records),s.SIZE) for j in range(2))
    return s.Model(gates,first),control,(pin(wire(source)),pin(wire(records)))


def alternatives(w,receiver,beta,fit,model,control):
    item = receiver.evidence()
    def apply(credits,rule):
        return tuple(sumprod(row,rule) for row in item.design(credits))
    credits = item.credits(model.gates)
    # No hidden labels or examiner objects are in scope.
    events = tuple((x,None if y is None else int(y<0)) for x,y in item.events)
    kept = tuple((x,y) for x,y in item.events if y is not None)
    sources = tuple(v for _,v in item.sources)
    original,_,_ = old.follow(w,item.initial,sources,events,beta,fit)
    paths,_ = original.state()
    count = tuple(int(s._accuracy(row,item.initial+kept)>0)*1000 for row in sources)
    own = s.normalized(fuse(item.initial,(),beta))
    for pair in kept:
        own = project(own,pair)
    gp = fuse(item.initial+kept,sources,beta)
    mean = old.io.average((fuse(item.initial+kept,(),beta),*sources),(1,1,1))
    rows = (apply(credits,model.motion),apply((1000,1000),control),apply(count,control),
            apply((0,1000),control),own,gp,paths[1],paths[3],paths[4],item.bank(credits),mean)
    return rows,credits


def trial(seed,cell,foreign,beta,fit,model,control):
    plans = [{} for _ in ARMS]
    later = [{},{}]
    finals,sets,retained,first,details = {},{},{},{},[]
    for w in W:
        initial,sources,contacts,start,end,wrong,rare,exam,prior,extra,_ = make(seed,w,*cell,foreign)
        first[w],finals[w],sets[w],retained[w] = start,end,exam,prior
        agent,trace = receive(w,initial,sources,contacts)
        rows,credits = alternatives(w,agent,beta,fit,model,control)
        for plan,row in zip(plans,rows,strict=True):
            plan[w] = row
        added = tuple((x,sign(x,end)) for x in extra)
        for x,label in added:
            ticket = agent.issue(x)
            agent.settle(ticket,ticket.chosen.answer==label)
        before = agent.evidence()
        k = Random(f'is-cut-{seed}-{w}').randrange(2)
        for index,j in enumerate((k,1-k)):
            agent = agent.without(sources[j][0])
            remain = sources[1-k:2-k] if index==0 else ()
            clean,_ = receive(w,initial,remain,contacts+added)
            state = agent.evidence()
            if state!=clean.evidence():
                raise ArithmeticError('stale revocation')
            later[index][w] = state.compile(model)
        details.append((wrong,credits,int(start!=end),trace,int(k),before.credits(model.gates)))
    tasks = [(w,x) for w in W for x in sets[w][:6]]
    pools = {w:iter(sets[w][6:]) for w in W}
    tasks.extend((w,next(pools[w])) for omit in W for _ in range(6) for w in W if w!=omit)
    tasks.extend((w,x) for w in W for x in retained[w])
    goals = [sign(x,(first if i>=96 else finals)[w]) for i,(w,x) in enumerate(tasks)]
    heads = [Head.build(weights) for weights in plans+later]
    answers = [h.solve(tasks) for h in heads]
    masks = [format(old.ht.bits(x==y for x,y in zip(row,goals,strict=True)),'030x') for row in answers]
    summary = (seed,W.index(rare),[(k,*c,change) for k,c,change,*_ in details],
               masks,len(heads[0].pack()),pin(wire((details,[h.weights for h in heads]))))
    return summary,old.ht.gp.lab.job(heads,tasks),answers


def legacy():
    oldfile = LEGACY.read_bytes()
    obj = json.loads(oldfile)
    return tuple(obj['beta_gp2']),tuple(map(tuple,obj['fit'])),pin(oldfile)


def run(courses=COURSES,motion=MOTION,tests=TEST,cells=CELLS):
    courses,motion,tests,cells = map(tuple,(courses,motion,tests,cells))
    seeds = courses+motion+tests
    if (not all((courses,motion,tests,cells))
            or any(type(i) is not int or i<0 for i in seeds)
            or len(set(seeds))!=len(seeds)
            or any(type(cell) is not tuple or cell not in CELLS
                   or type(cell[0]) is not int or type(cell[2]) is not bool for cell in cells)
            or len(set(cells))!=len(cells)):
        raise ValueError('invalid, repeated or overlapping experiment')
    beta,fit,base = legacy()
    model,control,marks = calibrate(courses,motion)
    groups = []
    for cell in cells:
        for foreign in (False,True):
            rows,jobs,expected = [],[],[]
            for seed in tests:
                row,job,output = trial(seed,cell,foreign,beta,fit,model,control)
                rows.append(row)
                jobs.append(job)
                expected.append(output)
            actual,mark = old.ht.gp.lab.restart(jobs)
            if wire(actual)!=wire(expected):
                raise ArithmeticError('different standalone responses')
            groups.append((cell,foreign,rows,mark))
    return dict(schema='vw-source-1',published=0,base=base,marks=marks,
                gates=model.gates,motion=model.motion,control=control,
                arms=ARMS+('after_one','after_both'),groups=groups)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
