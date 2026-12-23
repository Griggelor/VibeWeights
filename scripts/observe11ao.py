"""Reproduce the past before asking new questions of frozen representations."""
import json
import sys
import numpy as np
from autonomy11an import DATA, SEEDS, train_line, grade, material, Routes, encode, digest, require
from vibeweights.probe11ao import probe

OLD = DATA/'autonomy11an'


def emit(tag,**record):
    line = 'PT11AO '+tag+' '+encode(record)
    require(len(line)<7400,'large row')
    print(line,flush=True)


def inspect(net,other):
    state = net.save()
    result = probe(net,other[2],other[3])
    require(net.save()==state,'probe changed weights')
    return result


def compare(seed,first,other):
    weights = json.loads((DATA/'experience11am'/f'recipe{seed}.json').read_text())['learned']
    archive = json.loads((OLD/'result.json').read_text())
    for kind in ('live','cycle'):
        _,rows,states = train_line(seed,kind,*first[:3],weights,144)
        ref = next(r for r in archive if r['seed']==seed and r['mode']==kind)
        metrics = grade(states,first[3],first[2])
        require(all(v==ref[k] for k,v in metrics.items()),'original scores changed')
        require(ref['schedule']==digest([(r['c'],r['ids']) for r in rows]),'different choices')
        if kind=='live':
            require(rows==json.loads((OLD/f'events{seed}.json').read_text()),'different learning trace')
        for idx in (0,3,6):
            net = Routes.load(states[idx])
            random = Routes('private',seed)
            random.owner = net.owner.copy()
            base = Routes.load(states[0])
            base.owner = net.owner.copy()
            emit('PAST',seed=seed,kind=kind,t=24*idx,schedule=ref['schedule'],
                 loss=metrics['loss'][idx],hits=metrics['hits'][idx],
                 probe=inspect(net,other),random=inspect(random,other),base=inspect(base,other))


if __name__=='__main__':
    compare(SEEDS[int(sys.argv[1])],material(0),material(1))
