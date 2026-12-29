"""Fresh first and second exams under nonuniform and partially active rules."""
from dataclasses import replace
from itertools import product,combinations
from random import Random
import sys

if __package__:
    from . import transfer11gz as lab
else:
    import transfer11gz as lab

gp,t,W = lab.gp,lab.t,lab.WORDS
SEEDS = range(24928,25056)
FAMILIES = ('nonuniform','sparse')
FIRST = ('gp2','gh','mean','active','no_source','belief','expanded')
SECOND = ('held','all','last','adaptive','held_plus','all_plus','last_plus','adaptive_plus')


def expanded():
    rows = []
    for support in combinations(range(9),3):
        for signs in product((-1,1),repeat=3):
            values = [0]*9
            for k,v in zip(support,signs,strict=True):
                values[k] = v
            rows.append(tuple(values))
    return t.Space(lab.SPACE.directions+tuple(rows))


LARGE = expanded()


def rules(seed,family,phase):
    if family not in FAMILIES:
        raise ValueError('unknown family')
    result = {}
    for w in W:
        rng = Random(f'hl-transfer-{seed}-{family}-{phase}-{w}')
        base = gp.gh.target(seed,w) if not phase else gp.gh.pattern(rng.randrange(512))
        if family=='sparse':
            support = rng.sample(range(9),3)
            result[w] = tuple(z if j in support else 0 for j,z in enumerate(base))
        else:
            result[w] = tuple(z*rng.randint(1,7) for z in base)
    return result


def make(seed,family):
    slots,_,counts,demand,_,_,tasks = gp.materials(seed)
    truth = rules(seed,family,0)
    private = tuple(r for w in W for r in gp.gh.paid(
        f'hl-own-{seed}-{w}',(w,),truth,slots,396,counts[w]))
    later = gp.gh.paid(f'hl-more-{seed}',W,truth,slots,434,4)
    own = gp.Team.build('pupil',(),gp.Expert.build('home','own',dict.fromkeys(W,(0,)*9)))
    return slots,truth,counts,demand,own.learn(private).local,later,tasks


def round_two(space,log,given,extra):
    retained,cumulative,last,adaptive = {},{},{},{}
    switches = []
    for w in W:
        retained[w] = space.estimate(log[w],given[w]).row
        cumulative[w] = space.estimate(log[w]+extra[w],given[w]).row
        last[w] = space.estimate(extra[w][-4:]).row
        result,cut = space.update(log[w],extra[w],given[w])
        adaptive[w] = result.row
        switches.append(cut)
    return [t.Head.build(v) for v in (retained,cumulative,last,adaptive)],switches


def trial(seed,family,beta,first,second):
    data = make(seed,family)
    market = lab.packets(seed,'aligned',data)
    initial = lab.begin(data,market)
    log = lab.history(data)
    paid,own,path = lab.course(data,initial,log,market,True,'margin')
    _,private,active = lab.course(data,initial,log,market,False)
    given = lab.sources(paid)
    taught = gp.teach(paid,data[5])
    h = lab.extend(own,data[5])
    heads = [lab.f.combine(taught,beta),replace(taught,mode='gh').head(),taught.head(),
             lab.belief(lab.extend(private,data[5])),lab.belief(h),lab.belief(h,given),
             t.Head.build({w:LARGE.estimate(h[w],given[w]).row for w in W})]
    first.add([seed,family,path,active],heads,data)
    extra = lab.fresh(data[0])
    # Reserve eight disjoint paid contacts per activity. Shuffle the unused
    # positions before drawing a new exam with the original demand.
    for w in W:
        Random(f'hl-places-extra-{seed}-{w}').shuffle(extra[w])
    it = {w:iter(extra[w][8:]) for w in W}
    exam = tuple((w,next(it[w])) for w,_ in data[-1])
    if set(exam).intersection(data[-1]) or len(set(exam))!=96:
        raise ArithmeticError('reused a test item')
    change = rules(seed,family,1)
    turn = Random(f'hl-when-{seed}').choice((2,4,6))
    for world in ('stable','change'):
        changed = Random(f'hl-which-{seed}').sample(W,2) if world=='change' else []
        end = {w:change[w] if w in changed else data[1][w] for w in W}
        added = {w:tuple(lab.observe(data[1][w] if j<turn else end[w],x,dict(heads[5].weights)[w])
                         for j,x in enumerate(extra[w][:8])) for w in W}
        normal,cuts = round_two(lab.SPACE,h,given,added)
        wide,cuts2 = round_two(LARGE,h,given,added)
        if normal[0]!=heads[5] or wide[0]!=heads[6]:
            raise ArithmeticError('earlier head changed')
        second.add([seed,family,world,turn,changed,cuts,cuts2],normal+wide,(None,end,exam))


def run(seeds=SEEDS):
    gp.gh.validate(seeds,SEEDS)
    first,second = lab.Panel(),lab.Panel()
    beta = lab.coefficients()
    for seed in seeds:
        for family in FAMILIES:
            trial(seed,family,beta,first,second)
    return dict(schema='vw-shift-1',published=0,base=lab.BASE,first=FIRST,second=SECOND,
                before=first.publish(),after=second.publish())


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(lab.wire(run()).decode())
