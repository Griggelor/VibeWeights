"""Learn an admission method from earlier schools and test it before any grading."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
import numpy as np

from filter_trial import mappings, school, trial, split, SOURCE

TRAINING = 'b0e3d195adc2898e38e476ea40f09d8575d6c3567999dc0b2797f205dc7dbfc5'
METHODS = ('own','evidence','both','calibrated','latest')
FEATURES = ('latest','both','calibrated','evidence')


def features(ids):
    return tuple(sum(int(i>=0) for i in ids[k]) for k in FEATURES)


def fit():
    raw = Path(__file__).with_name('lt.json').read_bytes()
    if sha256(raw).hexdigest()!=TRAINING:
        raise ValueError('unknown training cohort')
    rows = json.loads(raw)['rows']
    training = []
    for f in range(12,24):
        offers = []
        for mode in ('all','half','none'):
            group = [r['arms'] for r in rows if r['f']==f and r['mode']==mode]
            x = features({k:a['ids'] for k,a in group[0].items()})
            paid = np.array([[r[k]['later'][1:] for k in METHODS] for r in group[:-1]])
            offers.append((x,paid.sum(axis=0)))
        training.append(offers)
    return training


def select(training, x):
    # Three offers per former school. Six times their mean is always integral.
    peers = []
    for offers in training:
        if len(offers)!=3:
            raise ValueError('incomplete school')
        distances = [sum(abs(a-b) for a,b in zip(x,y,strict=True)) for y,_ in offers]
        d = min(distances)
        tied = [values for dist,(_,values) in zip(distances,offers,strict=True) if dist==d]
        peers.append((d,sum(tied)*(6//len(tied))))
    if len(peers)<5:
        raise ValueError('need five independent peers')
    radius = sorted(d for d,_ in peers)[4]
    repairs,harms = sum(v for d,v in peers if d<=radius).T
    return dict(learn=METHODS[(repairs-harms).argmax()],safe=METHODS[(repairs-4*harms).argmax()],
                majority='latest' if x[1]>3 else 'evidence')


def decide(f, initial, local_teacher, foreign_teacher, training):
    order = Random(f'lj-{f}').sample(range(6),6)
    a,b = (trial.kl.teach(block)[order] for block in (local_teacher,foreign_teacher))
    out = {}
    for mode,bank in zip(('all','half','none'),(a,np.vstack((a[:3],b[3:])),b),strict=True):
        ids = mappings(initial,bank)
        choice = select(training,features(ids))
        # Construct only the selected impulse for each policy in isolation.
        students = {}
        for rule,method in choice.items():
            term = trial.lg.impulse(initial,bank,ids[method])
            students[rule] = trial.lg.Student.start(initial,np.stack((term*0,term),axis=1))
        out[mode] = choice,students
    return out


def evaluate(f,a,b,training):
    chosen = decide(f,a[:,10:16],a[:,:10],b,training)
    for row in school(f,a,b):
        t = row['t']
        choice,students = chosen[row['mode']]
        for rule,student in students.items():
            arm = row['arms'][choice[rule]]
            head = student.heads()[1]
            if trial.kl.jo.stamp(head)!=arm['head']:
                raise ArithmeticError('selected path differs from control')
            if t<10:
                students[rule] = student.advance(a[:,16+2*t:18+2*t])
        yield dict(row,choice=choice)


def run(raw):
    if sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('wrong source')
    training = fit()
    used, rows = set(), []
    offsets = [*range(24),*range(24,48,2)]
    panels = list(split(raw,schools=36,offsets=offsets))
    for f,(a,b) in enumerate(panels):
        used.update(row.tobytes() for block in (a,b) for row in block.reshape(-1,256))
        if len(used)!=(f+1)*324:
            raise ValueError('duplicate reservation')
        if f>=24:
            rows.extend(evaluate(f,a,b,training))
    return dict(schema='vw-policy-1',published=0,source=SOURCE,training=TRAINING,rows=rows)


if __name__ == '__main__':
    print(trial.kl.jo.wire(run(Path(sys.argv[1]).read_bytes())).decode())
