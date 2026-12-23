"""Additional controls fixed before reading performance outputs. No source-policy updates here."""
import json
import sys
import numpy as np
from autonomy11an import DATA,SEEDS,train_line,material,grade,emit,digest,require,Routes,rehearse
from vibeweights.autonomy11an import Experience,exercise
from vibeweights.self11am import losses


def schedule(seed,n):
    # Identical subject, question ids and budget to the original cyclic baseline.
    unseen = [set(range(96,384)) for _ in range(3)]
    result = []
    for t in range(n):
        c = t%3
        rng = np.random.default_rng([seed,t,2])
        ids = rng.choice(sorted(unseen[c]),4,replace=False).tolist() if t%2==0 else []
        unseen[c].difference_update(ids)
        result.append((c,ids))
    return result


def repeat(root,seed,stage,data,weights):
    train,monitor,feedback,test,meta = data
    n = 96 if stage else 144
    forced = schedule(seed,n)
    _,_,states = train_line(seed,'matched',train,monitor,feedback,weights,n,forced=forced)
    emit('FIXED',root=root,seed=seed,stage=stage,schedule=digest(forced),manifest=meta['digest'],
         **grade(states,test,feedback))
    if stage:
        return
    # Freeze all decisions first. Then replay them on a new pupil to measure
    # cross-domain side effects on test observations never used by the learner.
    trained,rows,_ = train_line(seed,'live',train,monitor,feedback,weights,n)
    pupil = Experience(seed,train,weights,'live')
    observed = []
    for t,r in enumerate(rows):
        pupil.t = t
        pupil.layout(n)
        c = r['c']
        pupil.known.confirm(c,r['ids'])
        bank = pupil.known.bank()
        before = losses(pupil.pupil,test)
        exercise(pupil.pupil,c,bank[c],weights,trained.method.programs[r['program']],
                 np.random.default_rng([seed,t,3]),r['steps'])
        observed.append((losses(pupil.pupil,test)-before).tolist())
        rehearse(pupil.pupil,bank,[(c+1)%3,(c+2)%3]*2,np.random.default_rng([seed,t,4]))
    require(pupil.pupil.equal(trained.pupil),'offline trajectory mismatch')
    for t in range(0,n,36):
        emit('EXAM',root=root,history=digest(rows),start=t,observed=observed[t:t+36])


if __name__ == '__main__':
    i = int(sys.argv[1])
    root = SEEDS[i]
    weights = json.loads((DATA/'experience11am'/f'recipe{root}.json').read_text())['learned']
    repeat(root,root,0,material(0),weights)
    other = material(1)
    for j in range(2):
        repeat(root,31000+2*i+j,1,other,weights)
