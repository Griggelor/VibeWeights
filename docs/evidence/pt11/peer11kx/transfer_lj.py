"""One donor encounter, then ten lessons alone in a separate process."""
from hashlib import sha256
import json
from random import Random
from pathlib import Path
import sys

import numpy as np
from trial import restore, OWN, FOREIGN, ks, kk
from scripts import prior11lg as trial, strategy11kr as kr
from vibeweights.portable11jo import predict

KY = '6da4daf7df2a153790b96b9ee65b7dc1a4eaf59b1679de1077c5c3a226934530'
LOCAL = (0,4,15,18,20)
GUEST = (1,5,9,25,26)
ARMS = ('own',*trial.ARMS,'live')


def reserve(folder):
    raw = Path(__file__).with_name('ky.json').read_bytes()
    if sha256(raw).hexdigest()!=KY:
        raise ValueError('unexpected third partition')
    comments, blocked, authors, threads = restore(folder)
    def take(left, right, n, m, groups):
        prior = len(blocked.rows)
        limits = dict.fromkeys(kk.LABELS,0) | dict.fromkeys(left,n) | dict.fromkeys(right,m)
        rows,reasons = ks._select(comments,limits,blocked,authors,threads)
        a,b = [ks._blocks(rows,keys,groups,width//groups) for keys,width in ((left,n),(right,m))]
        if len(blocked.rows)!=prior+len(left)*n+len(right)*m:
            raise ValueError('overlap between groups')
        doc = dict(excluded=reasons,authors=len(authors),threads=len(threads),
                   own=kk.jo.digest(a.tobytes()),foreign=kk.jo.digest(b.tobytes()))
        return doc,a,b
    past = take(OWN,FOREIGN,432,72,9)[0]
    if dict(kk=ks.KK,**past)!=json.loads(raw)['data']:
        raise ValueError('third partition differs')
    limits = dict.fromkeys(kk.LABELS,0) | dict.fromkeys(LOCAL,264) | dict.fromkeys(GUEST,60)
    limits.update({6:162,17:162})
    rows,reasons = ks._select(comments,limits,blocked,authors,threads)
    def stack(own):
        outputs = []
        for f in range(6):
            middle = (6 if f<3 else 17) if own else (17 if f<3 else 6)
            keys = sorted((LOCAL if own else GUEST) + (middle,))
            width = 44 if own else 10
            group = []
            for key in keys:
                start = f*width if key!=middle else (f%3)*width + (0 if own else 132)
                group.append(rows[key][start:start+width])
            outputs.append(group)
        return np.asarray(outputs,dtype='<i2')
    a,b = stack(True),stack(False)
    if len({v.tobytes() for x in (a,b) for v in x.reshape(-1,2048)})!=1944:
        raise ValueError('incomplete rotating class assignment')
    meta = dict(authors=len(authors),threads=len(threads),excluded=reasons,
                own=kk.jo.digest(a.tobytes()),foreign=kk.jo.digest(b.tobytes()))
    if len(threads)!=17752 or len(authors)!=17752:
        raise ValueError('fourth partition differs')
    return dict(ky=KY,**meta), a, b


def records(f, native, other):
    if native.shape!=(6,44,2048) or other.shape!=(6,10,2048):
        raise ValueError('incomplete school')
    order = Random(f'lj-{f}').sample(range(6),6)
    a,b = [kr.kl.teach(block)[order] for block in (native[:,:10],other)]
    lessons,exam = native[:,10:36], native[:,36:]
    initial = lessons[:,:6]
    for mode,bank in zip(('all','half','none'),(a,np.stack([*a[:3],*b[3:]]),b),strict=True):
        mapping = trial.lg.links(initial,bank)
        terms = np.stack([np.zeros((2048,6)),*(trial.lg.impulse(initial,bank,mapping[k])
                                              for k in trial.ARMS)],axis=1)
        state = trial.lg.Student.start(initial,terms)
        history = trial.detached(state,lessons[:,6:])
        for t,heads in enumerate(history):
            n = 6+2*t
            x = lessons[:,:n]
            local = kr.kl.jy.Local.fit(x)
            if (not np.array_equal(heads,trial.dual(x,terms))
                    or not np.array_equal(heads[0],local.own)):
                raise ArithmeticError('different student after restart')
            live = kr.compile_one('mutual',x,local,bank,None)
            methods = dict(zip(ARMS,(*heads,live),strict=True))
            result = {k:dict(head=kk.jo.stamp(h),later=None) for k,h in methods.items()}
            for phase,batch in (('fixed',exam),('later',lessons[:,n:n+2])):
                if not batch.shape[1]:
                    continue
                truth = np.arange(6).repeat(batch.shape[1])
                answers = {k:predict(batch.reshape(-1,2048),w)[0]==truth for k,w in methods.items()}
                own = answers['own']
                for k,hit in answers.items():
                    result[k][phase] = [int(hit.sum()),int((hit&~own).sum()),int((~hit&own).sum())]
            yield dict(f=f,t=t,mode=mode,ids=mapping['latest'].tolist(),**result)


def run(folder):
    data,native,other = reserve(folder)
    rows = [r for f in range(6) for r in records(f,native[f],other[f])]
    return dict(schema='vw-transfer-1',published=0,data=data,rows=rows)


if __name__ == '__main__':
    print(kk.jo.wire(run(sys.argv[1])).decode())
