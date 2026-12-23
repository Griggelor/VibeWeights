"""Exploratory paired diagnosis after observing a neglected subject. No policy promotion."""
import json
import sys
import numpy as np
from autonomy11an import DATA,SEEDS,material,grade,emit,digest,require
from stable11an import pauses
from vibeweights.autonomy11an import Experience,Method


class Saturating(Method):
    def decide(self,t,loss,gaps,known,available,effects,age,rng):
        # The original feature is elapsed time divided by twelve. Only change its scale.
        return super().decide(t,loss,gaps,known,available,effects,12*np.tanh(age/12),rng)


def examine(root,seed,data,weights):
    train,monitor,feedback,test,meta = data
    trials = {}
    for mode in ('linear','bounded'):
        obj = Experience(seed,train,weights,'live')
        if mode=='bounded':
            obj.method = Saturating()
        states = [obj.pupil.save()]
        rows = []
        maximum = np.zeros(3)
        for t in range(144):
            obj.layout(144)
            rows.append(obj.step(monitor,feedback))
            maximum = np.maximum(maximum,obj.age)
            if (t+1)%24==0:
                states.append(obj.pupil.save())
        pauses(seed,states,obj.pupil,obj.known.bank())
        if seed==root and mode=='linear':
            path = DATA/'autonomy11an'/f'events{seed}.json'
            require(digest(rows)==digest(json.loads(path.read_text())),'reference mismatch')
        gram = obj.method.gram
        trials[mode] = (states,dict(history=digest(rows),
            subjects=[sum(r['c']==c for r in rows) for c in range(3)],
            bought=[len(v)-96 for v in obj.known.ids],longest=maximum.astype(int).tolist(),
            terminal=obj.age.astype(int).tolist(),
            coefficient=float(np.linalg.solve(gram,obj.method.rhs)[4]),
            bonus_bound=float(.18*np.sqrt(np.linalg.inv(gram)[4,4]))))
    for mode,(states,detail) in trials.items():
        emit('AGE',root=root,seed=seed,mode=mode,manifest=meta['digest'],
             **grade(states,test,feedback),**detail)


if __name__ == '__main__':
    i = int(sys.argv[1])
    root = SEEDS[i]
    weights = json.loads((DATA/'experience11am'/f'recipe{root}.json').read_text())['learned']
    data = material(0)
    for seed in (root,32000+i):
        examine(root,seed,data,weights)
