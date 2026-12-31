"""Forward-only school transfer and a distinct leave-one-school-out comparison."""
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from vibeweights.strategy11kr import Strategy, features, METHODS, CHANNELS
from vibeweights.projection11kq import learn
from vibeweights.portable11jo import predict

if __package__:
    from . import project11kq as kq
else:
    import project11kq as kq

kl = kq.kl
KQ = '42c78404ca3ada6932a06f9c2ce2cba775eaa37e9c9363c0c92eb26f4e7fde1f'
STUDY = tuple(product(('past','loo'),(1,4),CHANNELS))


def fit(history, school, protocol, channel):
    if protocol not in ('past','loo'):
        raise ValueError('unknown study')
    prior = [r for r in history if r['seed'] < school or
             (protocol == 'loo' and r['seed'] > school)]
    return Strategy.fit([r['x'] for r in prior],[r['effects'] for r in prior],channel)


def prepare(lessons,local,bank):
    ids = kl.jy.assigned(local.own,bank,local.cutoff)
    return features(local.own,bank,lessons.shape[1],ids)


def compile_one(method,lessons,local,bank,model):
    """The selected path needs no predictions from unchosen alternatives."""
    if bank is None or method == 'own':
        return local.own.copy()
    if method in ('single','project'):
        return learn(lessons,bank,[method])[method][0]
    if method == 'kd':
        return kl.jy.compile_head(local.own,[kl.kd.decide(model,local,bank)])
    if method in ('mutual','full'):
        ids = kl.jy.ju.links(local.own,bank,0)[method]
        level = 2
    elif method in ('quarter','half'):
        ids = kl.jy.assigned(local.own,bank,local.cutoff)
        level = 1 if method == 'quarter' else 2
    else:
        raise ValueError('unknown intervention')
    weights = level*(ids>=0).astype(np.int64)
    return kl.jy.compile_head(local.own,[(bank,ids,weights)])


def inspect(lessons,local,bank,model,exam,old,new,mode,t):
    """Laboratory audit after selection, never an input to a current policy."""
    _,matrix = learn(lessons,bank)['project']
    signs = [''.join('0+-'[int(np.sign(v))] for v in column) for column in matrix.T]
    heads = {k:compile_one(k,lessons,local,bank,model) for k in METHODS}
    if not np.array_equal(compile_one('project',lessons,local,None,model),heads['own']):
        raise ArithmeticError('withdrawal')
    forecast = {}
    for method,w in heads.items():
        if method in METHODS[:4]:
            ref = old['own'] if method=='own' else old['cases'][mode]['scores'][method]
            offset = 80
        else:
            ref = new[mode][method]
            offset = 0 if t else 80
        out = predict(exam,w)[0]
        if kl.jo.stamp(w) != ref[0] or out.tolist() != ref[1][offset:offset+16]:
            raise ArithmeticError('incompatible KL/KQ decision')
        forecast[method] = out
    truth = np.arange(8).repeat(2)
    hit = forecast['own']==truth
    effects = []
    for out in forecast.values():
        right = out==truth
        effects.append([int((right & ~hit).sum()),int((hit & ~right).sum())])
    return signs,effects,heads,forecast


def run(folder, kk=kl.KK, first=kq.KL, second=KQ):
    raw = [(Path(folder)/f).read_bytes() for f in ('kl.json','kq.json')]
    if [kl.jo.digest(b) for b in raw] != [first,second]:
        raise ValueError('different KL or KQ archive')
    before, after = map(json.loads,raw)
    if after['kl'] != first or before['data'] != kk:
        raise ValueError('mismatched lineage')
    train,_ = kl.pools(folder,kk)
    model = kl.kd.load(kl.kd.ARCHIVE/'kd_fit.json')
    history = []
    for j,examples in enumerate(train):
        seed = 28100+j
        # Freeze the entire policy before either side of this school starts.
        policies = {c:fit(history,seed,'past',c) for c in CHANNELS}
        pending = []
        for side,local,_,banks in kl.prepare(examples,seed):
            a,b = [r['schools'][2*j+side]['stages'] for r in (before,after)]
            for t in range(12):
                n = 2+2*t
                lessons = local[:,:n]
                state = kl.jy.Local.fit(lessons)
                for mode,bank in banks.items():
                    x = prepare(lessons,state,bank)
                    picks = [policies[c].choose([x],p)[0] for _,p,c in STUDY[:6]]
                    selected = compile_one(METHODS[picks[0]],lessons,state,bank,model)
                    questions = local[:,n:n+2].reshape(-1,2048)
                    live = predict(questions,selected)[0]
                    signs,effects,heads,forecasts = inspect(lessons,state,bank,model,questions,
                                                          a[t],b[t],mode,t)
                    path = METHODS[picks[0]]
                    if (not np.array_equal(heads[path],selected)
                            or not np.array_equal(forecasts[path],live)):
                        raise ArithmeticError('different selected deployment')
                    base = a[t]['own'][1][80:96]
                    gold = np.arange(8).repeat(2)
                    repairs, harms = effects[picks[0]]
                    if (live==gold).sum() != (gold==base).sum()+repairs-harms:
                        raise ArithmeticError('selection not applied')
                    pending.append(dict(seed=seed,side=side,t=t,mode=mode,x=x,
                                        signs=signs,effects=effects,picks=picks))
        history.extend(pending)
    for seed in range(28100,28108):
        held = [r for r in history if r['seed']==seed]
        for protocol,price,channel in STUDY[6:]:
            policy = fit(history,seed,protocol,channel)
            for row,action in zip(held,policy.choose([r['x'] for r in held],price),strict=True):
                row['picks'].append(action)
    return dict(schema='vw-choice-1',published=0,kq=second,rows=history)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: strategy11kr.py KK_KL_KQ_DIRECTORY')
    print(kl.jo.wire(run(sys.argv[1])).decode())
