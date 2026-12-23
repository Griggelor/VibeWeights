"""Post-hoc omission control. Reproduce each start and the same subsequent lessons."""
import json
import sys
import numpy as np
from material11am import material
from vibeweights.course11ak import Pupil
from vibeweights.lesson11am import SEEDS,rehearse


def omit(seed,train):
    net = Pupil('shared',seed+50000)
    rehearse(net,train,list(range(3))*24,np.random.default_rng(seed+300))
    for c in range(3):
        clone = Pupil.load(net.save())
        rehearse(clone,train,[(c+1)%3,(c+2)%3]*8,np.random.default_rng([seed,c,42]))
        yield c,net,clone


if __name__ == '__main__':
    i = int(sys.argv[1])
    train,_,_,exam,_,manifest = material()
    for seed in [SEEDS[i],*range(26000+8*i,26008+8*i)]:
        scores = [[c,a.error(c,exam[c]),b.error(c,exam[c])] for c,a,b in omit(seed,train)]
        print('PT11AM OMIT',json.dumps(dict(seed=seed,manifest=manifest,scores=scores),allow_nan=False))
