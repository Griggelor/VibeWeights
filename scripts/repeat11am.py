"""Additional stability check after the first four pupils. No new recipe fitting."""
from pathlib import Path
import json
import sys
from material11am import material
from vibeweights.course11ak import Pupil
from vibeweights.lesson11am import SEEDS,apply_recipe


def repeat(index):
    source = SEEDS[index]
    path = Path('docs/evidence/pt11/experience11am')/f'recipe{source}.json'
    record = json.loads(path.read_text())
    weights = {k:record[k] for k in ('initial','learned')}
    train,_,_,exam,_,manifest = material()
    for i in range(8):
        seed = 26000+index*8+i
        runs = list(apply_recipe(seed,train,weights))
        scores = []
        for c,method,stats,states in runs:
            losses = [Pupil.load(s).error(c,exam[c]) for s in states]
            scores.append([c,method,*losses])
        yield dict(seed=seed,source=source,manifest=manifest,scores=scores)


if __name__ == '__main__':
    for row in repeat(int(sys.argv[1])):
        print('PT11AM REPEAT',json.dumps(row,allow_nan=False))
