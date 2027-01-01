"""LQ: fixed unseen UCI Letter Recognition panel. See docs/PT11LQ_PLAN.md."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
import numpy as np

from experiment import school, trial

SOURCE = '2b89f3602cf768d3c8355267d2f13f2417809e101fc2b5ceee10db19a60de6e2'


def split(raw, schools=12):
    labels,attr = [],[]
    for line in raw.splitlines():
        key,*numbers = line.split(b',')
        labels.append(ord(key)-65)
        attr.append([int(n) for n in numbers])
    x = np.asarray(attr,dtype=np.int64)
    labels = np.asarray(labels)
    if (x.shape!=(20000,16) or x.min()<0 or x.max()>15 or
            labels.min()<0 or labels.max()>25):
        raise ValueError('bad alphabet')
    _,inverse,count = np.unique(x,axis=0,return_inverse=True,return_counts=True)
    pool = {}
    for i in range(26):
        rows = np.flatnonzero((labels==i)&(count[inverse.reshape(-1)]==1)).tolist()
        Random('lq-'+chr(i+65)).shuffle(rows)
        pool[i] = rows
    def take(keys, size):
        out = np.zeros((6,size,256),dtype=np.int64)
        for k,key in enumerate(keys):
            remaining = pool[key]
            if len(remaining)<size:
                raise ValueError('insufficient distinct letters')
            values = x[remaining[:size]]
            del remaining[:size]
            out[k,np.arange(size)[:,None],16*np.arange(16)+values] = 256
        return out
    for f in range(schools):
        first = f if f<24 else 2*f-24
        order = [(first+k)%26 for k in range(26)]
        active = order[:6] if f<24 else [k for k in order if len(pool[k])>=44][:6]
        others = order[6:12] if f<24 else [k for k in order if k not in active and len(pool[k])>=10][:6]
        if len(active)!=6 or len(others)!=6:
            raise ValueError('incomplete letter groups')
        yield take(active,44),take(others,10)


def controls(all_examples,x):
    own = all_examples[:,10:]
    similarity = x @ own.reshape(-1,256).T
    nearest = np.argsort(-similarity,axis=1,kind='stable')[:,:5]//own.shape[1]
    votes = np.eye(6,dtype=int)[nearest].sum(axis=1)
    pooled = trial.kl.teach(all_examples)
    return dict(knn1=nearest[:,0],knn5=votes.argmax(1),pooled=(x @ pooled.T).argmax(1))


def run(raw):
    if sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('unexpected UCI input')
    rows = [r for f,(a,b) in enumerate(split(raw)) for r in school(f,a,b,extra=controls)]
    return dict(schema='vw-alphabet-1',published=0,source=SOURCE,rows=rows)


if __name__ == '__main__':
    print(trial.kl.jo.wire(run(Path(sys.argv[1]).read_bytes())).decode())
