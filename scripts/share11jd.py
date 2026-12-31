"""Estimate local participation from observed conflicts, then apply a frozen rule."""
from math import sumprod
from random import Random
import json
import sys
import numpy as np

from vibeweights import share11jd as jd
from vibeweights.specialists11gh import pin,wire
if __package__:
    from . import judge11jc as jc
else:
    import judge11jc as jc

lab,ink = jc.lab,jc.ink
MODES = ('clean','reversed','foreign','both','copy','one','absent')
TEACH = range(27568,27576)
FROZEN = '165e59777d51d885a35e53151b6a2971df272058bc5cc48826bb3033a67fa910'


def select(seed,x,y):
    start = 1000 if len(y)==60000 else 0
    slots = tuple(tuple(Random(f'jd-{seed}-{k}').sample(np.flatnonzero(y==k).tolist()[start:],93))
                  for k in range(10))
    pixels = {i:tuple(map(int,x[i])) for block in slots for i in block}
    if len(set(pixels.values())) != 930:
        raise ArithmeticError('duplicate split image')
    teachers = tuple(lab.prepare(pixels,slots,j,seed) for j in range(45))
    return slots,pixels,teachers


def batches(lesson,j,count,teach):
    slots,pixels,teachers = lesson
    origin = teachers[j][0]
    def take(first,stop):
        return tuple((lab.center(pixels[i],origin),target)
                     for k,target in zip(lab.PAIRS[j],(1,-1),strict=True)
                     for i in slots[k][first:stop])
    return take(64,62+count),take(62+count,64+count),take(85,93) if teach else ()


def offers(seed,j,mode,teachers):
    side = Random(f'jd-side-{seed}-{j}').randrange(2)
    rows = [v.fitted for v in teachers[j][3]]
    if mode == 1:
        rows[side] = tuple(-x for x in rows[side])
    if mode in (2,3):
        others = [k for k,p in enumerate(lab.PAIRS) if set(p).isdisjoint(lab.PAIRS[j])]
        for k in (range(2) if mode==3 else (side,)):
            source = Random(f'jd-alien-{seed}-{j}-{k}').choice(others)
            rows[k] = teachers[source][3][k].fitted
    if mode == 4:
        rows[1] = rows[0]
    if mode == 5:
        rows = rows[:1]
    if mode == 6:
        rows = []
    return tuple((str(i),row) for i,row in enumerate(rows))


def receive(view,held,beta):
    trial = jd.Trial(view,beta)
    votes = []
    for x,label in held:
        ticket,other = trial.ask(x)
        votes.append((ticket.answer,other))
        trial.close(ticket,ticket.answer==int(label<0))
    paid = trial.snapshot().examples[len(view.examples):]
    evidence = jd.assemble(view,paid,beta)
    return evidence,votes


def records(x,y,beta):
    for seed in TEACH:
        lesson = select(seed,x,y)
        for j in range(45):
            for count in (5,21):
                first,held,probes = batches(lesson,j,count,True)
                base = lab.ridge(first)
                for mode in range(5):
                    view = jd.Snapshot(base,offers(seed,j,mode,lesson[2]),first)
                    e,_ = receive(view,held,beta)
                    for x1,y1 in probes:
                        ticket,other = e.signal(x1)
                        yield e.features,jd.outcome(ticket,other,ticket.answer==int(y1<0))


def mixed(seed):
    rare = Random(f'jd-rare-{seed}').randrange(10)
    order = Random(f'jd-mix-{seed}').sample(range(45),45)
    return rare, [(5 if rare in pair or order.index(j)%2 else 21,order.index(j)%7)
                  for j,pair in enumerate(lab.PAIRS)]


def learn_pair(seed,lesson,j,count,beta,model):
    first,held,_ = batches(lesson,j,count,False)
    initial = lab.ridge(first)
    states = []
    for mode in range(len(MODES)):
        given = offers(seed,j,mode,lesson[2])
        view = jd.Snapshot(initial,given,first)
        e,votes = receive(view,held,beta)
        heads = e.candidates(model)
        if mode==0:
            swapped = jd.Snapshot(initial,given[::-1],first)
            if jd.assemble(swapped,held,beta) != e:
                raise ArithmeticError('changed donor order')
            survivor = view.without('1')
            removed = (jd.assemble(survivor,held,beta),jd.assemble(survivor.without('0'),held,beta))
        if mode in (5,6) and e!=removed[mode-5]:
            raise ArithmeticError('wrong state after withdrawal')
        if mode==5 and states[4][0] != heads:
            raise ArithmeticError('copy changed contribution')
        if mode==6 and (len(set(heads)) != 1 or heads[0]!=states[0][0][5]):
            raise ArithmeticError('no local fallback')
        states.append((heads,e.fraction(model),e.validation,votes,e.features))
    return states


def school(seed,data,beta,model):
    x,y,exam,gold = data
    lesson = select(seed,x,y)
    origins = [p[0] for p in lesson[2]]
    bank = {(count,j):learn_pair(seed,lesson,j,count,beta,model)
            for count in (5,21) for j in range(45)}
    rare,layout = mixed(seed)
    panels = [(f'{c}-{name}',[(c,i)]*45) for c in (5,21) for i,name in enumerate(MODES)]
    panels.append(('mixed',layout))
    for title, plan in panels:
        active = [bank[c,j][mode] for j,(c,mode) in enumerate(plan)]
        layers,shares,choices,votes,signals = zip(*active,strict=True)
        weights = tuple(zip(*layers,strict=True))
        ballot = ink.deploy(weights,origins,exam)
        altered = [j for j,(_,mode) in enumerate(plan) if mode!=0]
        yield (seed,title,pin(wire(lesson[0])),pin(wire((weights,votes,signals,plan))),
               jc.score(gold,ballot,altered,weights,rare),shares,choices,rare)


def run(path=None):
    data = jc.images(path,500,700)
    beta = jc.frozen()
    if path is None:
        model,conflicts = jd.fit(records(*data[:2],beta))
        first = 27576
    else:
        raw = (jc.HERE/'jd.json').read_bytes()
        if pin(raw) != FROZEN:
            raise ValueError('changed JD calibration')
        previous = json.loads(raw)
        model,conflicts = tuple(previous['model']),previous['conflicts']
        first = 27584
    rows = []
    for seed in range(first,first+8):
        rows.extend(school(seed,data,beta,model))
    return dict(schema='vw-share-1',published=0,fit=jc.FIT,model=model,conflicts=conflicts,arms=jd.ARMS,
                dataset='uci' if path is None else 'mnist',size=len(data[3]),rows=rows)


if __name__ == '__main__':
    if len(sys.argv)>2:
        raise SystemExit('usage: share11jd.py [digits.npz]')
    print(wire(run(*sys.argv[1:])).decode())
