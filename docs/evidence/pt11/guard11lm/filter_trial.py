"""New LQ cohorts. No query labels used in admission or further feedback."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
import numpy as np

from experiment import trial
from letters import split, SOURCE
from vibeweights.admit11lt import supported
from vibeweights import partial11ju as ju
from vibeweights.portable11jo import predict


def mappings(initial,bank):
    head = trial.kl.teach(initial)
    latest = ju.links(head,bank,0)['mutual']
    both = latest.copy()
    for block in np.split(initial,2,axis=1):
        half = ju.links(trial.kl.teach(block),bank,0)['mutual']
        both[half!=latest] = -1
    calibrated = latest.copy()
    sim = ju.products(head,bank)
    cutoff = ju.calibrate(initial)
    calibrated[sim[np.arange(len(head)),latest]<=cutoff] = -1
    accepted = supported(initial,bank,latest)
    return dict(own=np.full_like(latest,-1),latest=latest,both=both,calibrated=calibrated,
                evidence=accepted,shifted=np.roll(accepted,1))


def school(f,native,other):
    order = Random(f'lj-{f}').sample(range(6),6)
    a,b = [trial.kl.teach(block)[order] for block in (native[:,:10],other)]
    lessons,exam = native[:,10:36], native[:,36:]
    initial = lessons[:,:6]
    for mode,bank in zip(('all','half','none'),(a,np.vstack((a[:3],b[3:])),b),strict=True):
        labels = mappings(initial,bank)
        terms = np.stack([trial.lg.impulse(initial,bank,ids) for ids in labels.values()],axis=1)
        state = trial.lg.Student.start(initial,terms)
        for t,heads in enumerate(trial.detached(state, lessons[:,6:])):
            n = 6+2*t
            if not np.array_equal(heads,trial.dual(lessons[:,:n],terms)):
                raise ArithmeticError('wrong continuation')
            arms = {k:dict(head=trial.kl.jo.stamp(h),ids=labels[k].tolist(),later=None)
                    for k,h in zip(labels,heads,strict=True)}
            for phase,batch in (('fixed',exam),('later',lessons[:,n:n+2])):
                if not batch.shape[1]:
                    continue
                truth = np.arange(6).repeat(batch.shape[1])
                correct = [predict(batch.reshape(-1,256),h)[0]==truth for h in heads]
                own = correct[0]
                for k,hit in zip(labels,correct,strict=True):
                    arms[k][phase] = [int(hit.sum()),int((hit&~own).sum()),int((~hit&own).sum())]
            yield dict(f=f,mode=mode,t=t,arms=arms)


def run(raw):
    if sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('unexpected alphabet source')
    rows = []
    used = set()
    for f,(a,b) in enumerate(split(raw,schools=24)):
        for row in np.vstack((a.reshape(-1,256),b.reshape(-1,256))):
            used.add(row.tobytes())
        if len(used)!=(f+1)*324:
            raise ValueError('overlapping alphabet schools')
        if f>=12:
            rows.extend(school(f,a,b))
    return dict(schema='vw-filter-1',published=0,source=SOURCE,rows=rows)


if __name__ == '__main__':
    print(trial.kl.jo.wire(run(Path(sys.argv[1]).read_bytes())).decode())
