"""Additional initializations and a matched duration control for representation learning."""
import json
import sys
from inquiry11ao import run,grade,emit,SEEDS,Routes,require,digest,budget
from material11ao import datasets
from cross11ao import EVIDENCE


def repeat(index,first,second):
    seed = 48100+index
    _,_,source = run(seed,'free',*first[:3])
    _,_,regular = run(seed,'cycle',*first[:3])
    require(source[0]==regular[0],'different foundation')
    methods = {str(s):json.loads((EVIDENCE/f'policy{s}.json').read_text()) for s in SEEDS}
    methods.update(cold=None,cycle=None)
    train,monitor,feedback,test,meta = second
    for age,state in [('basic',source[0]),('grown',source[6]),('regular',regular[6])]:
        body = Routes.load(state).p[:,:513].copy()
        for rep in range(2):
            init = 49100+rep
            for donor,prior in methods.items():
                if age=='regular' and prior is not None:
                    continue
                mode = 'cycle' if donor=='cycle' else 'free'
                _,rows,snaps = run(init,mode,train,monitor,feedback,72,prior,body,init+90)
                scores = grade(snaps,test,feedback)
                emit('REPEAT',seed=seed,rep=rep,age=age,donor=donor,turns=72,
                     body=digest(body.tolist()),incoming=digest(prior) if prior else None,
                     target=meta['digest'],late=scores['late'],retained=scores['retained'],
                     initial=scores['loss'][0],end=scores['loss'][-1],history=digest(rows),
                     **budget(rows))


if __name__=='__main__':
    repeat(int(sys.argv[1]),*datasets())
