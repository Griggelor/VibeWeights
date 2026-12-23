"""Post-hoc confidence diagnostic. Use only development scores to fit temperature."""
import json
import sys
import numpy as np
from inquiry11ao import run,Routes,digest,require,emit,SEEDS,DATA
from material11ao import datasets,material
from autonomy11an import train_line


def scaled(p,t):
    logits = np.log(p.clip(1e-300))/t
    values = np.exp(logits-logits.max(axis=1,keepdims=True))
    return values/values.sum(axis=1,keepdims=True)


def metrics(p,y):
    correct = p.argmax(1)==y
    return dict(loss=float(-np.log(p[np.arange(len(y)),y].clip(1e-12)).mean()),
                brier=float(np.square(p-np.eye(6)[y]).sum(1).mean()),
                certainty=float(p.max(1).mean()),hits=int(correct.sum()),
                very_wrong=int((~correct & (p.max(1)>=.90)).sum()))


def measure(pupil,cal,test):
    result = []
    for c,((x,y),(xx,yy)) in enumerate(zip(cal,test)):
        p = pupil.scores(c,x)
        t = min(2.**np.linspace(-2,3,81),key=lambda a:metrics(scaled(p,a),y)['loss'])
        exam = pupil.scores(c,xx)
        adjusted = scaled(exam,t)
        require(np.array_equal(exam.argmax(1),adjusted.argmax(1)),'changed decisions')
        result.append(dict(temperature=float(t),before=metrics(exam,yy),after=metrics(adjusted,yy)))
    return result


if __name__=='__main__':
    seed = SEEDS[int(sys.argv[1])]
    old = material(0)
    fresh,_ = datasets()
    for mode in ('past','free','cycle','weak','accuracy','solo'):
        if mode=='past':
            data = old
            weights = json.loads((DATA/'experience11am'/f'recipe{seed}.json').read_text())['learned']
            _,rows,states = train_line(seed,'live',*data[:3],weights,144)
        else:
            data = fresh
            _,rows,states = run(seed,mode,*data[:3])
        for k in (0,3,6):
            emit('CAL',seed=seed,mode=mode,t=k*len(rows)//6,history=digest(rows),
                 scores=measure(Routes.load(states[k]),data[1],data[3]))
