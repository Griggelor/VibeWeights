"""Price optional replays on the same paid stream and export plain GM rows."""
from random import Random
import sys

from vibeweights import effort11hy as effort
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import anticipate11hx as hx
else:
    import anticipate11hx as hx

ht = hx.ht
W = ht.WORDS
FAMILIES = ht.hl.FAMILIES
WORLDS = ('stable','abrupt','novel','axis','return','gradual','noise','missing')
TRAIN = range(25216,25344)
TEST = range(25344,25376)
CLOCK = range(25376,25388)
# The learned allocation runs before comparison paths. No candidate cache
# or observation stream is exposed to schedule().
ARMS = ('priority','project','bank','economy','periodic','mistakes','hl','ht','hx','free')
LIMITS = (2,0,0,0,2,2,4,4,4,4)
ARMS_FULL = ('hl','ht','hx')


def world_data(seed,family,world,start):
    if world not in WORLDS:
        raise ValueError('unknown stream')
    kind = {'noise':'stable','missing':'novel','return':'abrupt','axis':'abrupt'}.get(world,world)
    end,changed = ht.target(seed,family,kind,start)
    if world=='axis':
        for w in changed:
            j = Random(f'hy-axis-{seed}-{w}').choice([i for i,v in enumerate(start[w]) if v])
            end[w] = tuple(-v if i==j else v for i,v in enumerate(start[w]))
    return end,changed


def stream(seed,family,world,prepared):
    """Build simulator-side outcome masks, never passed to the scheduler."""
    data,_,_,_,rare,visits = prepared
    start = data[1]
    end,changed = world_data(seed,family,world,start)
    lessons = {}
    for w in W:
        n = len(visits[w])
        affected = Random(f'hy-mask-{seed}-{w}').sample(range(n),n//4)
        labels = []
        for j,x in enumerate(visits[w]):
            goal = ht.moving(start[w],end[w],j,n,world)
            if world=='return' and j>=2*n//3:
                goal = start[w]
            answer = int(dot(goal,x)<0)
            if j in affected:
                if world=='noise':
                    answer ^= 1
                elif world=='missing':
                    answer = None
            labels.append((x,answer))
        lessons[w] = tuple(labels)
    return (start if world=='return' else end),changed,lessons


def learn(prepared, lessons, beta, expired=lambda:False):
    _,_,initial,sources,_,_ = prepared
    states,actions = [],[]
    for w in W:
        agent = effort.Learner.from_paid(w,initial[w],sources[w],beta)
        choices = []
        for x,label in lessons[w]:
            decision = agent.issue(x)
            choices.append(decision.answer)
            agent.finish(decision,None if label is None else decision.answer==label)
            expired()  # Observe time even during mandatory work. The base path always completes.
        states.append(agent.snapshot())
        actions.append(ht.bits(choices))
    return tuple(states),actions


def invoice(prepared,beta,router):
    _,_,initial,sources,_,_ = prepared
    def calculate(s,deadline):
        return effort.replay(s,initial[s.word],sources[s.word],beta,ht.lab.SPACE,
                             ht.hl.LARGE,router,deadline)
    return calculate


def training(seed,beta,router,*,ordered=False):
    family = FAMILIES[seed%2]
    world = WORLDS[seed//2%8]
    prep = ht.prepare(seed,family)
    end,_,lessons = stream(seed,family,world,prep)
    states,actions = learn(prep,lessons,beta)
    replay = invoice(prep,beta,router)
    samples = []
    spare = ht.lab.fresh(prep[0][0])
    for s in states:
        w = s.word
        bill = replay(s,lambda:False)
        extras,n = bill.rows,bill.work
        if n!=1+len(s.lessons):
            raise ArithmeticError('unaccounted training replay')
        rows = (s.projected,s.bank,*extras)
        # Disjoint from purchased lessons, visits and exam. Freeze all
        # predictions before scoring the one executed bank action.
        candidates = [x for x in spare[w] if x not in prep[-1][w]]
        if not ordered:
            Random(f'ij-sample-{seed}-{w}').shuffle(candidates)
        probes = candidates[:8]
        if len(set(probes))!=8 or any((w,x) in prep[0][-1] for x in probes):
            raise ArithmeticError('invalid paid probes')
        hits = [0]*len(rows)
        for x in probes:
            proposals = [int(dot(row,x)<0) for row in rows]
            action = proposals[1]
            success = action==int(dot(end[w],x)<0)
            for k,v in enumerate(proposals):
                hits[k] += int((v==action)==success)
        samples.append((s.signals,tuple(hits)))
    return (seed,actions,samples)


def limits(policy):
    return ('priority' if policy=='free' else policy),LIMITS[ARMS.index(policy)]


def trial(seed,family,world,prepared,beta,router,coef):
    goal,changed,lessons = stream(seed,family,world,prepared)
    states,actions = learn(prepared,lessons,beta)
    demand = prepared[0][3]
    pay = invoice(prepared,beta,router)
    models,bills = [],[]
    for arm in ARMS:
        policy,limit = limits(arm)
        rows,log = effort.apply(states,demand,coef,policy,limit,pay,seed)
        if (sum(n>0 for _,_,_,n in log)>limit or any(r!=u for _,r,u,_ in log)):
            raise ArithmeticError('unexpected grant')
        models.append(ht.lab.t.Head.build(rows))
        bills.append([sum(used*5**W.index(w) for w,_,used,_ in log),
                      sum(n for _,_,_,n in log)])
    exam = prepared[0][-1]
    targets = [int(dot(goal[w],x)<0) for w,x in exam]
    plans = [h.solve(exam) for h in models]
    masks = [f'{ht.bits(a==b for a,b in zip(plan,targets,strict=True)):024x}' for plan in plans]
    record = (seed,family,world,W.index(prepared[4]),ht.bits(w in changed for w in W),
              actions,bills,masks,len(models[0].pack()))
    return record,ht.gp.lab.job(models,exam),plans


def run(training_seeds=TRAIN,tests=TEST):
    ht.gp.gh.validate(training_seeds,TRAIN)
    ht.gp.gh.validate(tests,TEST)
    beta,router = ht.lab.coefficients(),hx.train()
    # Original published question order. Use sample11ij.py for the corrected cohort.
    training_rows = [training(seed,beta,router,ordered=True) for seed in training_seeds]
    coef = effort.fit(r for _,_,samples in training_rows for r in samples)
    records,checks = [],[]
    for family in FAMILIES:
        jobs,expected = [],[]
        for seed in tests:
            prepared = ht.prepare(seed,family)
            for world in WORLDS:
                record,job,plans = trial(seed,family,world,prepared,beta,router,coef)
                records.append(record)
                jobs.append(job)
                expected.append(plans)
        received,mark = ht.gp.lab.restart(jobs)
        if wire(received)!=wire(expected) or pin(wire(expected))!=mark:
            raise ArithmeticError('different standalone inference')
        checks.append(mark)
    return dict(schema='vw-effort-1',published=0,base=hx.REFERENCE,training=training_rows,
                coefficients=coef,arms=ARMS,limits=LIMITS,rows=records,checks=checks)


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
