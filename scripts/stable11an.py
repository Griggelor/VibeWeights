"""Post-hoc sensitivity. Remove structural changes, never change the primary protocol."""
from pathlib import Path
import json
import sys
import numpy as np
from autonomy11an import DATA,SEEDS,material,grade,emit,digest,require,Routes,rehearse
from vibeweights.autonomy11an import Experience


def follow(seed,kind,train,monitor,feedback,weights,n,method=None):
    """Two live banks see exactly the same minibatches, including generated inputs."""
    obj = Experience(seed,train,weights,kind,method)
    original = obj.pupil
    stable = Routes.load(original.save())
    update = original.update
    changes = 0

    def teach(c,x,y):
        nonlocal changes
        update(c,x,y)
        stable.update(c,x,y)
        changes += 1
    original.update = teach
    snaps = [[p.save()] for p in (original,stable)]
    rows = []
    for t in range(n):
        obj.layout(n)
        rows.append(obj.step(monitor,feedback))
        if (t+1)%(n//6)==0:
            for states,pupil in zip(snaps,(original,stable)):
                states.append(pupil.save())
        if t==n//3-1:
            require(original.equal(stable),'early divergence')
    require(changes+sum(len(v['ids']) for v in rows)==n*12,'wrong replay cost')
    for states,pupil in zip(snaps,(original,stable)):
        pauses(seed,states,pupil,obj.known.bank())
    return snaps,rows


def pauses(seed,states,pupil,bank):
    for c in range(3):
        other = Routes.load(pupil.save())
        rehearse(other,bank,[(c+1)%3,(c+2)%3]*12,np.random.default_rng([seed,c,517]))
        states.append(other.save())


def run(root,seed,stage,data,weights):
    train,monitor,feedback,test,meta = data
    path = DATA/'autonomy11an'
    prior = json.loads((path/f'method{root}.json').read_text()) if stage else None
    n = 96 if stage else 144
    paired,rows = follow(seed,'live',train,monitor,feedback,weights,n,prior)
    require(digest(rows)==digest(json.loads((path/f'events{seed}.json').read_text())),
            'original trace differs')
    results = dict(original=paired[0],identical_inputs=paired[1])
    questions = {}
    for kind in (('live','cold','cycle','weak') if stage else ('live','cycle','weak')):
        obj = Experience(seed,train,weights,'live' if kind=='cold' else kind,
                         prior if kind=='live' else None)
        states = [obj.pupil.save()]
        bought = [0,0,0]
        for t in range(n):
            # No layout changes at any point in this comparison.
            row = obj.step(monitor,feedback)
            bought[row['c']] += len(row['ids'])
            if (t+1)%(n//6)==0:
                states.append(obj.pupil.save())
        pauses(seed,states,obj.pupil,obj.known.bank())
        results[kind] = states
        questions[kind] = bought
    for name,snaps in results.items():
        emit('STABLE',root=root,seed=seed,stage=stage,mode=name,manifest=meta['digest'],
             history=digest(rows),purchases=questions.get(name),**grade(snaps,test,feedback))


if __name__ == '__main__':
    i = int(sys.argv[1])
    root = SEEDS[i]
    weights = json.loads((DATA/'experience11am'/f'recipe{root}.json').read_text())['learned']
    run(root,root,0,material(0),weights)
    other = material(1)
    for j in range(2):
        run(root,31000+2*i+j,1,other,weights)
