"""Separate acquisition and deployment. The checkpoint contains just two vectors."""
import json
from pathlib import Path
import sys
from vibeweights.course11ak import Pupil
from vibeweights.lesson11am import SEEDS, fit_recipe, apply_recipe
from material11am import material,origin


def acquire(seed,path):
    data,source = origin()
    result = fit_recipe(*data,seed)
    path.write_text(json.dumps({k:result[k] for k in ('initial','learned')},allow_nan=False))
    return dict(seed=seed,source=source,**result)


def evaluate(seed,path):
    weights = json.loads(path.read_text())
    train,_,_,exam,_,manifest = material()
    runs = list(apply_recipe(seed,train,weights))
    scores = []
    for c,method,stats,states in runs:
        record = dict(c=c,method=method,**stats)
        for k,state in zip(('before','early','late'),states):
            pupil = Pupil.load(state)
            record[k] = [pupil.error(j,batch) for j,batch in enumerate(exam)]
        scores.append(record)
    return dict(seed=seed,manifest=manifest,scores=scores)


if __name__ == '__main__':
    phase,index,filename = sys.argv[1:]
    run = {'acquire':acquire,'evaluate':evaluate}[phase]
    print('PT11AM',phase.upper(),json.dumps(run(SEEDS[int(index)],Path(filename)),
                                             separators=(',',':'),allow_nan=False))
