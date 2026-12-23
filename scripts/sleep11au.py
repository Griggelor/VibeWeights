"""Rehearse following a shift of the teaching distribution. All copies are disposable."""
from pathlib import Path
import json
import numpy as np
from campus11au import Bank, Course, Learner, announce, seal, require


def copy(net):
    return Learner.load([a.copy() for a in net.arrays()])


def retention(pupil,name):
    x,y=pupil.bank.train[name]
    seen=pupil.count[name]>0
    # Deliberately concentrate subsequent practice on the lower half of output classes.
    cutoff=pupil.bank.widths(name)[1]//2
    new=np.flatnonzero(y<cutoff)
    old=np.flatnonzero((y>=cutoff)&seen)
    require(min(len(old),len(new))>0,'empty comparison')
    teacher=pupil.heads[name]
    test,labels=pupil.bank.test[name]
    def metrics(net):
        right=np.concatenate([net.scores(pupil.bank.encode(name,test[i:i+512])).argmax(1)
                              for i in range(0,len(test),512)])==labels
        return [int(right[labels>=cutoff].sum()),int(right[labels<cutoff].sum())]
    scores=dict(before=metrics(teacher),sizes=[int((labels>=cutoff).sum()),int((labels<cutoff).sum())])
    rng=np.random.default_rng([pupil.seed,701])
    plans=[]
    for _ in range(128):
        fresh=rng.choice(new,64)
        ids=rng.choice(old,16)
        forecasts=teacher.scores(pupil.bank.encode(name,x[ids])).argmax(1)
        plans.append((fresh,ids,forecasts))
    for mode in ('only','direct','mixed','dream'):
        net=copy(teacher)
        for fresh,ids,forecasts in plans:
            if mode=='only':
                a,b=x[fresh],y[fresh]
            else:
                a=x[np.r_[fresh[:48],ids]]
                k={'direct':16,'mixed':8,'dream':0}[mode]
                b=np.r_[y[fresh[:48]],y[ids[:k]],forecasts[k:]]
            net.learn(pupil.bank.encode(name,a),b)
        scores[mode]=metrics(net)
    return scores


if __name__=='__main__':
    folder=Path('student')
    info=json.loads((folder/'free-16384.json').read_text())
    bank=Bank('material.npz')
    pupil=Course.resume(bank,folder/info['file'],info['token'])
    scores={name:retention(pupil,name) for name in pupil.heads}
    require(seal(*pupil.export())==info['token'],'teacher changed')
    announce('SLEEP',dict(seed=pupil.seed,scores=scores))
