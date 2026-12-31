"""Which transferred coordinates matter, and does each fixed repair last?"""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

from transfer_lj import reserve, trial, predict, kk, kr

LJ = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'
ARMS = ('own','latest','seen','new')


def histogram(before, now):
    # Row-major ordering AA, AB, BA, BB for each pair of correctness bits.
    codes = before[0].astype(int)*8 + before[1]*4 + now[0]*2 + now[1]
    return np.bincount(codes,minlength=16).tolist()


def records(f, native, other):
    order = Random(f'lj-{f}').sample(range(6),6)
    a,b = [kr.kl.teach(block)[order] for block in (native[:,:10],other)]
    lessons,exam = native[:,10:36], native[:,36:]
    initial = lessons[:,:6]
    seen = initial.any(axis=(0,1))
    for mode,bank in zip(('all','half','none'),(a,np.vstack((a[:3],b[3:])),b),strict=True):
        mapping = trial.lg.links(initial,bank)['latest']
        whole = trial.lg.impulse(initial,bank,mapping)
        terms = np.stack([np.zeros_like(whole),whole,whole*seen[:,None],whole*~seen[:,None]],axis=1)
        if not np.array_equal(terms[:,2]+terms[:,3],whole):
            raise ArithmeticError('parts are not complementary')
        state = trial.lg.Student.start(initial,terms)
        history = trial.detached(state, lessons[:,6:])
        for t,heads in enumerate(history):
            n = 6+2*t
            if not np.array_equal(heads,trial.dual(lessons[:,:n],terms)):
                raise ArithmeticError('different student after restart')
            result = {k:dict(head=kk.jo.stamp(h),later=None) for k,h in zip(ARMS,heads,strict=True)}
            for phase,batch in (('fixed',exam),('later',lessons[:,n:n+2])):
                if not batch.shape[1]:
                    continue
                truth = np.arange(6).repeat(batch.shape[1])
                hits = [predict(batch.reshape(-1,2048),w)[0]==truth for w in heads]
                own = hits[0]
                if not t and phase=='fixed':
                    reference = hits
                for j,(k,hit) in enumerate(zip(ARMS,hits,strict=True)):
                    result[k][phase] = [int(hit.sum()),int((hit&~own).sum()),int((~hit&own).sum())]
                    if phase=='fixed':
                        result[k]['transition'] = histogram((reference[0],reference[j]),(own,hit))
            yield dict(f=f,t=t,mode=mode,occupied=int(seen.sum()),**result)


def run(folder):
    raw = Path(__file__).with_name('lj.json').read_bytes()
    if sha256(raw).hexdigest()!=LJ:
        raise ValueError('unexpected LJ result')
    data,native,other = reserve(folder)
    lj = json.loads(raw)
    if data!=lj['data']:
        raise ValueError('different fourth panel')
    rows = [r for f in range(6) for r in records(f,native[f],other[f])]
    for row,old in zip(rows,lj['rows'],strict=True):
        if (any(row[k]!=old[k] for k in ('mode','f','t')) or
                any(row[k][p]!=old[k][p] for k in ('own','latest') for p in ('head','fixed','later'))):
            raise ArithmeticError('LJ reference diverged')
    return dict(schema='vw-parts-1',published=0,lj=LJ,rows=rows)


if __name__ == '__main__':
    print(kk.jo.wire(run(sys.argv[1])).decode())
