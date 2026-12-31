"""Reconstruct local and transferred heads from independent image fits."""
from hashlib import sha256
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy
import sys

HERE = Path(__file__).resolve().parent
jd = runpy.run_path(str(HERE.parent/'judge11jc'/'verify_jd.py'))
inputs = runpy.run_path(str(HERE/'verify_inputs.py'))
c = jd['c']
pairs, rnd, wire, digest, blend = (jd[k] for k in ('pairs','rnd','wire','digest','blend'))
arms = jd['ARMS']+['size','quality','frozen','guard']


def prepared(path, code):
    raw = (HERE.parent/'judge11jc'/'jd.json').read_bytes()
    if sha256(raw).hexdigest() != jd['FROZEN']:
        raise ValueError('changed participation fit')
    model = json.loads(raw)
    if model['conflicts'] != 3376 or model['fit'] != c['FIT']:
        raise ValueError('different learning conditions')
    if path is None:
        name, data = 'uci', c['images'](None,500,700)
    else:
        name, *data = inputs['load'](path, code)
        if len(data[1]) != 60000:
            raise ValueError('unexpected training partition')
    return name, data, c['frozen'](), model['model']


def tasks(seed):
    rare = Random(f'jd-rare-{seed}').choice(range(10))
    ranks = Random(f'jd-mix-{seed}').sample(range(45),45)
    order = [ranks.index(i) for i in range(45)]
    for n in (5,21):
        for label, mode in zip(('one','two','alien','both'), (5,0,7,3), strict=True):
            yield f'{n}-{label}', [(n,mode)]*45, rare
    yield 'mixed', [(5 if rank%2 or rare in pair else 21,rank%7)
                    for pair, rank in zip(pairs, order, strict=True)], rare
    for n in (5,13,21):
        yield f't{n}', [(n, 3*int(rank%2 != int(n==13))) for rank in order], rare
    yield 'removed', [(21,6)]*45, rare


def lessons(x, slots, origins, j, counts):
    first, held = [], []
    for k, n, sign in zip(pairs[j], counts, (1,-1), strict=True):
        if not 5 <= n <= 29:
            raise ValueError('outside the available lessons')
        data = [(tuple((6*x[i]-origins[j]).tolist()),sign) for i in slots[k][64:64+n]]
        first.extend(data[:-2])
        held.extend(data[-2:])
    return tuple(first), tuple(held), ()


def offers(seed,j,sources,mode):
    table = list(jd['choices'](seed,j,sources))
    if mode == 7:
        return table[3][:1]
    if mode == 4:
        return table[4]*2
    return table[mode]


def heads(scenario, given, model, n, previous=None, retain=False):
    unique = tuple(dict.fromkeys(given))
    own, ext, f, pick, votes, ja = scenario(unique)
    part = min(1000,max(0,rnd(sumprod(model,f),10**6))) if any(ext) else 1000
    size = rnd(1000*n,n+64*len(unique))
    quality = rnd(10**7*n,10000*n+64*len(unique)*max(0,f[6])**2)
    guard = any(ext) and f[2] <= 0
    rows = [blend(own,ext,k) for k in [part,*jd['GRID'],pick]]+[ja]
    rows.extend(blend(own,ext,k) for k in [size,quality])
    if not retain:
        rows.append(blend(own,ext,part if previous is None else previous))
    rows.append(rows[5] if guard else rows[0])
    return rows,part,pick,votes,f,size,quality,guard


def school(data,seed,beta,model):
    x,y,exam,gold = data
    slots, origins, sources, _ = jd['material'](x,y,seed)
    bank = {}
    frozen = [None]*45
    panels = {}
    for name,layout,rare in tasks(seed):
        active=[]
        for j,(count,mode) in enumerate(layout):
            key = j,count
            if key not in bank:
                batch = lessons(x,slots,origins,j,(count,count))
                bank[key] = jd['scenario'](batch,beta)
            src = offers(seed,j,sources,mode)
            prior = frozen[j] if name in ('t13','t21') else None
            values = heads(bank[key],src,model,2*count,prior)
            if name == 't5':
                frozen[j] = values[1]
            active.append((values,(count,count),mode,len(src)))
        panels[name] = evaluate(active,origins,exam,gold,rare)
    return dict(seed=seed, slots=digest(slots), rare=rare, panels=panels)


def evaluate(active,origins,exam,gold,rare):
    values, counts, modes, received = zip(*active,strict=True)
    groups, parts, _, votes, signals, _, _, guards = zip(*values,strict=True)
    changed = {i for i,k in enumerate(modes) if k != 0}
    details = list(zip(votes,signals,counts,modes,received,strict=True))
    weights = list(zip(*groups,strict=True))
    _, score = c['report'](groups,origins,exam,gold,changed,rare)
    return dict(bound=digest((weights,details)), marks=score, shares=parts,
                veto=sum(guards), available=sum(received))


def verify(raw,manifest,start,rebuild):
    data = json.loads(raw)
    if (type(data) is not dict or type(data.get('schools')) is not list
            or len(data['schools']) != 8 or wire({**data,'schools':[]}) != wire(manifest)):
        raise ValueError('different image record, inputs or calibration')
    for seed, actual in enumerate(data['schools'],start):
        expected = rebuild(seed)
        if wire(expected) != wire(actual):
            raise ValueError(f'different image decision, proof or cost at school {seed}')
        manifest['schools'].append(expected)
    if wire(manifest)+b'\n' != raw:
        raise ValueError('noncanonical image record')
    print(manifest['schema'],manifest['dataset'],'verified',len(manifest['schools']),'schools')


def check(raw,path=None):
    name,data,beta,model = prepared(path,'ji')
    start = {'uci':27616,'fashion':27624,'kmnist':27632}[name]
    manifest = dict(schema='vw-domain-1',published=0,fit=c['FIT'],prior=jd['FROZEN'],
                    dataset=name,size=len(data[-1]),arms=arms,schools=[])
    verify(raw,manifest,start,lambda seed: school(data,seed,beta,model))


if __name__ == '__main__':
    if len(sys.argv)>3:
        raise SystemExit('usage: verify_ji.py [record [input_directory]]')
    check((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'ji.json').read_bytes(),
          sys.argv[2] if len(sys.argv)>2 else None)
