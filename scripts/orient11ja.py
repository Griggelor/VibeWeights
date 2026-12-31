"""Learn on UCI training images only, apply unchanged to a separate MNIST panel."""
from pathlib import Path
from math import sumprod
from random import Random
import sys
import json
import numpy as np

from vibeweights import orient11ja as ja
from vibeweights.specialists11gh import wire,pin
if __package__:
    from . import ink11iy as ink
else:
    import ink11iy as ink

lab=ink.lab
ARMS=('learn','positive','no_local','one','flip','empirical','accept','mean','local','is')
TRAIN=range(27528,27536)
DEVELOP=range(27536,27544)
EXAM=range(27544,27552)


def school(seed,x,y,offset=0):
    ids=tuple(tuple(Random(f'ja-split-{seed}-{k}').sample(np.flatnonzero(y==k).tolist()[offset:],81))
              for k in range(10))
    images={i:tuple(map(int,x[i])) for block in ids for i in block}
    if len(set(images.values()))!=810:
        raise ArithmeticError('duplicated calibration image')
    prepared=tuple(lab.prepare(images,ids,j,seed) for j in range(45))
    return ids,images,prepared


def perturb(seed,j,condition,prepared):
    order=Random(f'ja-order-{seed}').sample(range(45),45)
    if condition==3:
        condition=1 if j in order[:15] else 2 if j in order[15:30] else 0
    if condition not in (0,1,2):
        raise ValueError('invalid condition')
    origin,initial,events,original=prepared[j]
    revised=list(original)
    side=Random(f'ja-side-{seed}-{j}').randrange(2)
    if condition==1:
        revised[side]=original[side].inverted()
    if condition==2:
        choices=[k for k,p in enumerate(lab.PAIRS) if not set(p)&set(lab.PAIRS[j])]
        other=Random(f'ja-other-{seed}-{j}').choice(choices)
        revised[side]=prepared[other][-1][side]
    return tuple(revised),bool(condition)


def capture(own,records,offers):
    return ja.Snapshot(own,tuple((str(i),v.fitted) for i,v in enumerate(offers)),records)


def curriculum(x,y):
    for seed in TRAIN:
        ids,images,prepared=school(seed,x,y)
        for j,(origin,initial,events,_) in enumerate(prepared):
            local=lab.ridge(initial+events)
            for condition in (0,1,2):
                offers,_=perturb(seed,j,condition,prepared)
                receiver=capture(local,initial+events,offers)
                design=receiver.design()
                for k,sign in zip(lab.PAIRS[j],(1,-1),strict=True):
                    for i in ids[k][73:81]:
                        decision,votes=receiver.predict(lab.center(images[i],origin))
                        feedback=decision.answer==int(sign<0)
                        yield from zip(design,ja.targets(decision,votes,feedback),strict=True)


def panels(first,events,local,offers,model,beta,j):
    history=first+events
    record=capture(local,history,offers)
    credits=record.weights(beta)
    empirical=tuple(10*features[1] for features in record.design())
    kept=record.without('0')
    before=record.combine(credits)
    one=kept.compile(beta)
    own=kept.without('1').compile(beta)
    if (one!=ja.Snapshot(local,(record.offers[1],),history).compile(beta)
            or own!=ja.Snapshot(local,(),history).compile(beta)
            or before!=ja.Snapshot(local,record.offers[::-1],history).compile(beta)):
        raise ArithmeticError('source order or withdrawal mismatch')
    direct=lab.play(j,first,events,tuple((str(k),v.direction) for k,v in enumerate(offers)))
    def positive(values):
        return record.combine(tuple(max(v,0) for v in values))
    return (before,positive(credits),record.combine(credits,False),one,
            record.combine(tuple(1000 if v>=0 else -1000 for v in empirical)),
            record.combine(empirical),positive(empirical),record.combine((1000,1000)),
            own,direct.evidence().compile(model)),credits


def run(path=None):
    base,(_,model,_)=ink.calibrated()
    x,y,exam,truth=ink.load(path,second=True)
    if path is None:
        beta=ja.fit(curriculum(x,y))
    else:
        frozen=(ink.ARCHIVE/'source11is/ja.json').read_bytes()
        if pin(frozen)!='a046ba912e5aed705e0a89ed54d7e2eea1fdeb1b3a61798aa484ab95c9fe68d5':
            raise ValueError('foreign calibration')
        beta=tuple(json.loads(frozen)['beta'])
    rows=[]
    for seed in (DEVELOP if path is None else EXAM):
        ids,_,prepared=school(seed,x,y,0 if path is None else 1000)
        origins=[record[0] for record in prepared]
        own=[lab.ridge(first+visits) for _,first,visits,_ in prepared]
        cache={}
        for condition in range(4):
            broken=[]
            paid=[]
            grants=[]
            for j,(_,first,events,_) in enumerate(prepared):
                offers,changed=perturb(seed,j,condition,prepared)
                case=j,offers
                if case not in cache:
                    cache[case]=panels(first,events,own[j],offers,model,beta,j)
                weights,credits=cache[case]
                if changed:
                    broken.append(j)
                if condition and ((not changed and weights!=clean[j]) or weights[8]!=clean[j][8]):
                    raise ArithmeticError('unaffected pair changed')
                paid.append(weights)
                grants.append(credits)
            if not condition:
                clean=paid
            heads=tuple(zip(*paid,strict=True))
            votes=ink.deploy(heads,origins,exam)
            results=[ink.results(truth,a,broken) for a in votes]
            rows.append((seed,condition,pin(wire(ids)),pin(wire(grants)),pin(wire(heads)),results))
    return dict(schema='vw-orient-1',published=0,base=base,dataset='uci' if path is None else 'mnist',
                size=len(truth),arms=ARMS,rows=rows,beta=beta)


if __name__=='__main__':
    if len(sys.argv)>2:
        raise SystemExit('supply the AV npz file or no argument for UCI')
    print(wire(run(*sys.argv[1:])).decode())
