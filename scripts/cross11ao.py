"""Cross the learner's hidden state with the origin of the teaching method."""
import sys
import json
import numpy as np
from inquiry11ao import run,grade,emit,SEEDS,Routes,require,digest,DATA,budget
from material11ao import datasets

EVIDENCE = DATA/'inquiry11ao'


def panel(seed,first,second,turns=72):
    original,events,states = run(seed,'free',*first[:3])
    source = next(v for v in json.loads((EVIDENCE/'result.json').read_text())
                  if v['seed']==seed and v['mode']=='free')
    require(digest(events)==source['history'] and digest(original.policy.save())==source['policy'],
            'different source pupil')
    bodies = {k:Routes.load(states[j]).p[:,:513].copy() for k,j in [('basic',0),('grown',6)]}
    methods = {str(s):json.loads((EVIDENCE/f'policy{s}.json').read_text()) for s in SEEDS}
    methods.update(cold=None,cycle=None)
    train,monitor,feedback,test,meta = second
    for rep in range(2):
        # Common output layer and random stream across pupils and donors within each repeat.
        init = 47100+rep
        for age,body in bodies.items():
            frozen = []
            for donor,prior in methods.items():
                mode = 'cycle' if donor=='cycle' else 'free'
                obj,rows,snaps = run(init,mode,train,monitor,feedback,turns,prior,body,init+90)
                frozen.append((donor,prior,rows,snaps))
            for donor,prior,rows,snaps in frozen:
                scores = grade(snaps,test,feedback)
                emit('CROSS',seed=seed,rep=rep,age=age,donor=donor,turns=turns,
                     body=digest(body.tolist()),incoming=digest(prior) if prior else None,
                     target=meta['digest'],late=scores['late'],retained=scores['retained'],
                     initial=scores['loss'][0],end=scores['loss'][-1],history=digest(rows),
                     **budget(rows))


if __name__=='__main__':
    panel(SEEDS[int(sys.argv[1])],*datasets())
