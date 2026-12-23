"""Post-hoc sensitivity to the reader, support selection, routing and head weights."""
import sys
import json
import numpy as np
from observe11ao import emit,SEEDS,Routes,train_line,DATA,OLD,require,digest
from material11ao import datasets,material
from inquiry11ao import run
from vibeweights.inquiry11ao import evaluate
from vibeweights.probe11ao import probe,_distance


def swap(start,end,mask):
    """Apply a common layout. Only measure, never resume optimization on these hybrids."""
    result = {}
    for inputs,outputs in ((0,0),(0,1),(1,0),(1,1)):
        net = Routes.load((start,end)[inputs])
        net.p[:,513:] = Routes.load((start,end)[outputs]).p[:,513:]
        net.owner = mask.copy()
        result[str(inputs)+str(outputs)] = net
    return result


def supports(data):
    for k in range(8):
        rng = np.random.default_rng(41140+k)
        order = np.concatenate([rng.permutation(16)+j*16 for j in range(6)])
        yield [(x[order],y[order]) for x,y in data]


def apart(net,test):
    # Within each class, participant 7 occupies the first 16 test windows and 8 the rest.
    out = {}
    for space in ('hidden','raw','output'):
        correct = []
        for c in (1,2):
            x,y = test[c]
            v = net.forward(c,x)[0] if space=='hidden' else net.scores(c,x) if space=='output' else x
            person = (np.arange(len(y))%32)//16
            d = _distance(v,v)
            d[person[:,None]==person] = np.inf
            correct.append(int((y[d.argmin(1)]==y).sum()))
        out[space] = correct
    return out


def inspect(seed,kind,states,exam,target):
    initial,half,end = states[0],states[3],states[6]
    final = Routes.load(end)
    hybrids = swap(initial,end,final.owner)
    details = {}
    for name,pupil in hybrids.items():
        details[name] = evaluate(pupil,exam).tolist()
    emit('LAYERS',seed=seed,kind=kind,grades=details)
    for name,pupil in [('initial',Routes.load(initial)),('half',Routes.load(half)),('end',final),
                       ('layout',hybrids['00'])]:
        checks = [probe(pupil,s,target[3]) for s in supports(target[2])]
        emit('READERS',seed=seed,kind=kind,time=name,apart=apart(pupil,target[3]),
             scores={k:{m:[v[k][m] for v in checks] for m in ('ridge','cross')}
                     for k in ('hidden','raw','output')})


if __name__=='__main__':
    seed = SEEDS[int(sys.argv[1])]
    old = material(0)
    fresh,target = datasets()
    weights = json.loads((DATA/'experience11am'/f'recipe{seed}.json').read_text())['learned']
    _,rows,snaps = train_line(seed,'live',*old[:3],weights,144)
    require(rows==json.loads((OLD/f'events{seed}.json').read_text()),'past mismatch')
    inspect(seed,'past',snaps,old[3],target)
    for mode in ('free','cycle'):
        _,rows,snaps = run(seed,mode,*fresh[:3])
        emit('REPLAY',seed=seed,mode=mode,history=digest(rows))
        inspect(seed,mode,snaps,fresh[3],target)
