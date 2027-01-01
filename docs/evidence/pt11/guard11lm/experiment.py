"""One source encounter, ten isolated LG updates, paired decisions before feedback."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np
from scripts import prior11lg as trial
from vibeweights.retention11lm import Guard

PEER = Path(__file__).resolve().parents[1]/'peer11kx'
DIGEST = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'


def counts(predictions, gold):
    own = predictions['own']==gold
    start = predictions['start']==gold
    out = {}
    for key,p in predictions.items():
        hit = p==gold
        out[key] = [int(x.sum()) for x in (hit, hit&~own, ~hit&own, ~hit&start,
                                           hit&~start, p!=predictions['own'])]
    return out


def school(f,native,other,prior=None,extra=None):
    if (native.shape[:2]!=(6,44) or other.shape!=(6,10,native.shape[2])
            or (prior is not None and len(prior)!=33)):
        raise ValueError('incomplete school')
    order = Random(f'lj-{f}').sample(range(6),6)
    a,b = [trial.kl.teach(block)[order] for block in (native[:,:10],other)]
    lessons,exam = native[:,10:36], native[:,36:]
    initial = lessons[:,:6]
    for j,(mode,bank) in enumerate(zip(('all','half','none'),(a,np.vstack((a[:3],b[3:])),b),strict=True)):
        ids = trial.lg.links(initial,bank)['latest']
        delta = trial.lg.impulse(initial,bank,ids)
        terms = np.stack((np.zeros_like(delta),delta),axis=1)
        state = trial.lg.Student.start(initial,terms)
        history = trial.detached(state, lessons[:,6:])
        learner = Guard(history[0,0])
        for t,heads in enumerate(history):
            n = 6+2*t
            if not np.array_equal(heads,trial.dual(lessons[:,:n],terms)):
                raise ArithmeticError('different head after restart')
            arms = {}
            for key,block in (('fixed',exam),('later',lessons[:,n:n+2])):
                if not block.shape[1]:
                    continue
                x = block.reshape(-1,native.shape[2])
                predictions = learner.predict(x,*heads)
                if extra is not None:
                    predictions.update(extra(native[:,:10+n],x))
                labels = np.arange(6).repeat(block.shape[1])
                for name,row in counts(predictions,labels).items():
                    arms.setdefault(name,dict(later=None))[key] = row
                if key=='later':
                    learner.teach(t,x,*heads,labels)
            if prior is not None:
                ref = prior[11*j+t]
                if (f,mode,t,ids.tolist())!=(ref['f'],ref['mode'],ref['t'],ref['ids']):
                    raise ValueError('LJ assignment changed')
                for k,head in zip(('own','latest'),heads,strict=True):
                    if (trial.kl.jo.stamp(head)!=ref[k]['head'] or
                            arms[k]['fixed'][:3]!=ref[k]['fixed'] or
                            (t<10 and arms[k]['later'][:3]!=ref[k]['later'])):
                        raise ArithmeticError('LJ contrast changed')
            yield dict(f=f,mode=mode,t=t,arms=arms)


def run(folder):
    from transfer_lj import reserve
    raw = (PEER/'lj.json').read_bytes()
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('unknown source partition')
    prior = json.loads(raw)
    meta,a,b = reserve(folder)
    if prior['data']!=meta:
        raise ValueError('different fourth partition')
    rows = [r for f in range(6) for r in school(f,a[f],b[f],prior['rows'][33*f:33*f+33])]
    return dict(schema='vw-guard-1',published=0,lj=DIGEST,rows=rows)


if __name__ == '__main__':
    print(trial.kl.jo.wire(run(sys.argv[1])).decode())
