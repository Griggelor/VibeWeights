"""Exploratory representation choice on the original course, never a new blind test."""
from pathlib import Path
import sys
import tempfile
import json
import numpy as np
from course11aj import material, SEEDS
from vibeweights.course11aj import train_course, schedule, pairs, BUDGETS, LocalHead


def maps(a,b):
    # All rows are in the same order. Keep modality-specific positions in products.
    hard = np.eye(55)[a[:,:5].argmax(1)*11+b.argmax(1)]
    return dict(original=np.hstack((abs(a-b),a*b,a+b)), ordered=hard,
                product=(a[:,:5,None]*b[:,None,:]).reshape(len(a),55))


def choose(features, left, right, y):
    """Four folds, purge both component items from all held-out training pairs."""
    choices = list(features)
    score = np.zeros(len(choices))
    required = 0
    for fold in range(4):
        # Positives and negatives are interleaved by the teacher.
        valid = np.arange(len(y))//2%4 == fold
        keep = ~(np.isin(left,left[valid]) | np.isin(right,right[valid]))
        if keep.sum()<2:
            continue
        required += int(valid.sum())
        for i,k in enumerate(choices):
            x = features[k]
            learner = LocalHead().fit(x[keep],np.eye(2)[y[keep]])
            score[i] += (learner.scores(x[valid]).argmax(1)==y[valid]).sum()
    return choices[int(score.argmax())],required


def run(seed, train, cal, test):
    net,_ = train_course('grow',seed,train,schedule(seed,train))
    def make(data,n,salt):
        (x,y),(v,z) = data['flower'],data['film']
        i,j,labels = pairs(y,z,True,n,[seed,2,salt])
        f = maps(net.forward(0,x)[1][i],net.forward(1,v)[1][j])
        return i,j,labels,f
    i,j,y,features = make(cal,128,0)
    _,_,gold,exam = make(test,256,1)
    results = []
    for n in BUDGETS:
        x = {k:v[:n] for k,v in features.items()}
        selected, covered = choose(x,i[:n],j[:n],y[:n])
        row = dict(n=n,selected=selected,covered=covered)
        for k,v in x.items():
            learner = LocalHead().fit(v,np.eye(2)[y[:n]])
            row[k] = int((learner.scores(exam[k]).argmax(1)==gold).sum())
        row['chosen'] = row[selected]
        results.append(row)
    return dict(seed=seed, results=results)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        train,cal,test,_,_ = material(Path(work),*sys.argv[1:])
        for seed in SEEDS:
            print('PT11AJ PAIR '+json.dumps(run(seed,train,cal,test),separators=(',',':')),flush=True)
