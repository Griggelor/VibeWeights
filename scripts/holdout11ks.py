"""Only closed KR schools may teach the strategy used in KS."""
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

import numpy as np
from vibeweights.portable11jo import predict

if __package__:
    from . import strategy11kr as kr, pools11ks as pools
else:
    import strategy11kr as kr
    import pools11ks as pools

kl = kr.kl
KR = '6ef9d460c61a514f7cd8a9d854d0bd83af233660ebe9459355047820726c423c'


def policies(raw,expected=KR):
    if kl.jo.digest(raw) != expected:
        raise ValueError('unexpected KR history')
    source = json.loads(raw)
    if (source['schema'] != 'vw-choice-1' or type(source['published']) is not int
            or source['published'] != 0 or len(source['rows']) != 576):
        raise ValueError('invalid KR history')
    return {k:kr.fit(source['rows'],28300,'past',k) for k in kr.CHANNELS}


def lesson(seed,t,mode,state,bank,model,selectors,batch):
    local = state.lessons
    x = kr.prepare(local,state,bank)
    picks = [selectors[k].choose([x],p)[0] for p,k in product((1,4),kr.CHANNELS)]
    selected = kr.compile_one(kr.METHODS[picks[0]],local,state,bank,model)
    active = predict(batch,selected)[0]
    # The following audit can compare all alternatives after the actual choice.
    heads,answers = [],[]
    for method in kr.METHODS:
        head = kr.compile_one(method,local,state,bank,model)
        heads.append(kl.jo.stamp(head))
        answers.append(predict(batch,head)[0])
    if (kl.jo.stamp(selected) != heads[picks[0]]
            or not np.array_equal(active,answers[picks[0]])
            or not np.array_equal(kr.compile_one(kr.METHODS[picks[0]],local,state,None,model),
                                  state.own)):
        raise ArithmeticError('selected path or withdrawal mismatch')
    gold = np.arange(8).repeat(2)
    hit = answers[0] == gold
    effects = [[int((~hit & (y==gold)).sum()),int((hit & (y!=gold)).sum())] for y in answers]
    return dict(seed=seed,t=t,mode=mode,x=x,effects=effects,picks=picks,heads=heads,own=int(hit.sum()))


def school(seed,native,foreign,model,selectors):
    if native.shape != (8,36,2048) or foreign.shape != (8,10,2048):
        raise ValueError('unexpected teaching schedule')
    order = Random(f'ks-{seed}').sample(range(8),8)
    a,b = kl.teach(native[:,:10])[order],kl.teach(foreign)[order]
    banks = dict(all=a,half=np.vstack((a[:4],b[4:])),none=b)
    stream = native[:,10:]
    for t in range(12):
        n = 2+2*t
        state = kl.jy.Local.fit(stream[:,:n])
        batch = stream[:,n:n+2].reshape(-1,2048)
        for mode,bank in banks.items():
            yield lesson(seed,t,mode,state,bank,model,selectors,batch)


def run(directory,reference):
    frozen = policies(Path(reference).read_bytes())
    model = kl.kd.load(kl.kd.ARCHIVE/'kd_fit.json')
    manifest,native,foreign = pools.build(directory)
    rows = []
    for j in range(16):
        rows.extend(school(28300+j,native[j],foreign[j],model,frozen))
    return dict(schema='vw-holdout-1',published=0,kr=KR,data=manifest,rows=rows)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: holdout11ks.py ORIGINAL_DIRECTORY KR_JSON')
    print(kl.jo.wire(run(*sys.argv[1:])).decode())
