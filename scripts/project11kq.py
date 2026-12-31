"""Paired one-pass projection study on the frozen KL prefix schedule."""
import json
from pathlib import Path
import sys

import numpy as np

from vibeweights.projection11kq import learn, MODES
from vibeweights.portable11jo import predict
if __package__:
    from . import window11kl as kl
else:
    import window11kl as kl

KL = 'a3ab1942840732b4f5ebcfbce9e9e5472a741069966517821168544f0d9ebc24'


def candidates(lessons, own, bank):
    maps = kl.jy.ju.links(own,bank,0)
    for k in ('mutual','full'):
        strength = 2*(maps[k]>=0).astype(np.int64)
        yield k,kl.jy.compile_head(own,[(bank,maps[k],strength)]),[]
    for k,(head,matrix) in learn(lessons,bank,MODES).items():
        yield k,head,np.count_nonzero(matrix,axis=0).tolist()


def evaluate(local, banks, exam, record):
    stages, exports = [], []
    for t, prior in zip(range(13),record,strict=True):
        lessons = local[:,:2+2*t]
        own = kl.teach(lessons)
        withdrawn, matrix = learn(lessons,None)['project']
        if (kl.jo.stamp(own) != prior['own'][0] or matrix.size
                or not np.array_equal(withdrawn,own)):
            raise ValueError('incompatible local revision or withdrawal')
        checks = {}
        blocks = ([exam] if t in (0,12) else [])
        if t < 12:
            blocks.append(local[:,2+2*t:4+2*t])
        questions = np.concatenate([block.reshape(-1,exam.shape[-1]) for block in blocks])
        for mode,bank in banks.items():
            if kl.jo.stamp(bank) != prior['cases'][mode]['revision']:
                raise ValueError('incompatible KL offer')
            methods = {}
            for k,head,degrees in candidates(lessons,own,bank):
                answers = predict(questions,head)[0].tolist()
                methods[k] = [kl.jo.stamp(head),answers,degrees]
                exports.append(head)
            checks[mode] = methods
        stages.append(checks)
    kl.jo.isolated(exports,exam.reshape(-1,2048))
    return stages


def run(folder, kk=kl.KK, expected=KL):
    raw = (Path(folder)/'kl.json').read_bytes()
    if kl.jo.digest(raw) != expected:
        raise ValueError('different KL reference')
    record = json.loads(raw)
    train,exam = kl.pools(folder,kk)
    schools = []
    for j,examples in enumerate(train):
        seed = 28100+j
        for side,local,_,banks in kl.prepare(examples,seed):
            prior = record['schools'][len(schools)]
            stages = evaluate(local,banks,exam[j,side::2],prior['stages'])
            schools.append(dict(seed=seed,side=side,stages=stages))
    return dict(schema='vw-projection-1',published=0,kl=expected,schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: project11kq.py KK_KL_DIRECTORY')
    print(kl.jo.wire(run(sys.argv[1])).decode())
