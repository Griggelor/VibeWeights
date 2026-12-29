"""Reconstruct the unseen rule families with an independent mask calculation."""
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).parent
g = runpy.run_path(str(HERE/'verify_gz.py'))
W,gp,gh,wire,digest,f,X = (g[k] for k in ('W','gp','gh','wire','digest','f','X'))
# A row is identified by its active positions and positive bits within them.
SUPPORT = [(mask,b) for mask in range(512) if mask.bit_count() in (3,9)
           for b in range(512) if b&mask==b]
ROWS = [tuple(z if mask>>i & 1 else 0 for i,z in enumerate(X[b])) for mask,b in SUPPORT]


@lru_cache(maxsize=512)
def match(i):
    return sum(1<<j for j,(mask,b) in enumerate(SUPPORT)
               if 2*((i^b)&mask).bit_count()<mask.bit_count())


@lru_cache(maxsize=1024)
def mass(source):
    active = sum((x!=0)<<j for j,x in enumerate(source))
    sign = sum((x>0)<<j for j,x in enumerate(source))
    n = active.bit_count()
    result = []
    for mask,b in SUPPORT:
        k = (active&mask).bit_count()
        i = ((b^sign)&mask&active).bit_count()
        result.append((8*4**(k-i)+2*4**i)*2**k*5**(n-k)+5**(n+1))
    return result


@lru_cache(maxsize=1024)
def combined(sources):
    if not sources:
        return [1]*len(ROWS),len(ROWS)
    a,b = map(mass,sources)
    values = [x*y for x,y in zip(a,b)]
    return values,sum(values)


@lru_cache(maxsize=4096)
def wide(observations,sources):
    feasible = (1<<len(ROWS))-1
    for i,negative in observations:
        feasible &= ~match(i) if negative else match(i)
    penalty = 1
    if not feasible:
        counts = [sum((2*((b^i)&m).bit_count()>m.bit_count())!=a for i,a in observations)
                  for m,b in SUPPORT]
        best = min(counts)
        penalty = 32**best
        feasible = sum(1<<j for j,c in enumerate(counts) if c==best)
    mass_,total = combined(sources)
    ids = []
    while feasible:
        j = feasible.bit_length()-1
        ids.append(j)
        feasible -= 1<<j
    return (tuple(sum(mass_[i]*ROWS[i][k] for i in ids) for k in range(9)),
            Fraction(sum(mass_[i] for i in ids),penalty*total))


def narrow(obs,sources):
    return g['row'](obs,sources),g['evidence'](obs,sources)


def rules(seed,kind,phase):
    targets = {}
    for w in W:
        rng = Random(f'hl-transfer-{seed}-{kind}-{phase}-{w}')
        baseline = X[rng.randrange(512)] if phase else gh['target'](seed,w)
        if kind=='sparse':
            selected = rng.sample(range(9),3)
            targets[w] = tuple(b*int(i in selected) for i,b in enumerate(baseline))
        else:
            targets[w] = tuple(b*rng.randint(1,7) for b in baseline)
    return targets


def test(seed,kind,first,second,beta):
    data = gp['materials'](seed)
    data[1].update(rules(seed,kind,0))
    log,offers = g['info'](seed,'aligned',data)
    purchased,trace = g['teach'](data,log,offers,'margin')
    own,local_trace = g['teach'](data,log,{})
    taught = g['more'](data,purchased)
    local = g['local'](taught)
    sources = {w:tuple(offers[s,w] for s in 'AB') for w in W}
    heads = [f['head'](local,{k:len(v) for k,v in taught.items()},offers,beta)]
    for tag in ('gh','uniform'):
        heads.append(gp['views'](tag,local,{k:(v,[]) for k,v in offers.items()}))
    heads += [g['build'](g['more'](data,own),{}),g['build'](taught,{}),g['build'](taught,offers),
              {w:wide(taught[w],sources[w])[0] for w in W}]
    g['append'](*first,[seed,kind,trace,local_trace],data,heads)
    extra = {}
    for w in W:
        slots = g['spare'](data[0],w)
        Random(f'hl-places-extra-{seed}-{w}').shuffle(slots)
        extra[w] = slots
    unused = {w:iter(extra[w][8:]) for w in W}
    tasks = [(w,X[next(unused[w])]) for w,_ in data[-1]]
    turn = Random(f'hl-when-{seed}').choice([2,4,6])
    shifted = rules(seed,kind,1)
    for world in ('stable','change'):
        changed = Random(f'hl-which-{seed}').sample(W,2) if world=='change' else []
        end = {w:shifted[w] if w in changed else data[1][w] for w in W}
        plans,cuts = [],[]
        for compute in (narrow,wide):
            models = [{},{},{},{}]
            selected = []
            for w in W:
                late = g['examples'](extra[w][:turn],data[1][w])+g['examples'](extra[w][turn:8],end[w])
                models[0][w] = compute(taught[w],sources[w])[0]
                models[1][w],initial_score = compute(taught[w]+late,sources[w])
                models[2][w] = compute(late[4:],())[0]
                scores = [56*initial_score]+[compute(taught[w]+late[:i],sources[w])[1]*
                                             compute(late[i:],())[1] for i in range(8)]
                pos = scores.index(max(scores))
                selected.append(pos-1 if pos else None)
                models[3][w] = compute(late[pos-1:],())[0] if pos else models[1][w]
            plans.extend(models)
            cuts.append(selected)
        g['append'](*second,[seed,kind,world,turn,changed,*cuts],(None,end,tasks),plans)


def reconstruct(seeds):
    raw = (g['OLD']/'fusion11gp2.json').read_bytes()
    if digest(raw)!=g['BASE']:
        raise ValueError('GP2 reference changed')
    beta = json.loads(raw)['weights']
    first,second = ([],[]),([],[])
    for seed in seeds:
        for kind in ('nonuniform','sparse'):
            test(seed,kind,first,second,beta)
    def report(pair):
        return dict(rows=pair[0],replay=digest(wire(pair[1])))
    return dict(schema='vw-shift-1',published=0,base=g['BASE'],
                first='gp2 gh mean active no_source belief expanded'.split(),
                second='held all last adaptive held_plus all_plus last_plus adaptive_plus'.split(),
                before=report(first),after=report(second))


if __name__=='__main__':
    expected = reconstruct(range(24928,25056))
    if wire(expected)+b'\n'!=(HERE/'shift11hl.json').read_bytes():
        raise ValueError('mismatched second examination')
    print('HL: 256 initial trials and 512 independent second exams verified')
