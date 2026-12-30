"""Re-estimate HX with rational arithmetic and replay every forecast independently."""
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
ht = runpy.run_path(str(HERE/'verify_ht.py'))
wire, digest, W, gh, gp, X = (ht[k] for k in ('wire','digest','W','gh','gp','X'))


def design(mistakes):
    count = len(mistakes)
    tails = mistakes[-4:]
    def rates(rows):
        return [100*sum(col)//len(rows) for col in zip(*rows)] if rows else [0]*9
    changed = [1-row[7] for row in mistakes]
    n = max(1,min(4,count))
    return ([100,100//(count+1),100*sum(changed)//max(1,count),100*sum(changed[-4:])//n,
             100*int(sum(changed[-4:])>2),100*(changed[-1] if count else 0)]
            + rates(mistakes)+rates(tails))


def regress(data):
    samples = []
    for row in data['rows']:
        for log in row[5]:
            past = []
            for v in log[0]:
                correct = (v//512)%2 if v>=1024 else 1-(v//512)%2
                miss = [((v>>j)&1)^correct for j in range(9)]
                samples.append(design(past)+[1000000*(1-m) for m in miss])
                past.append(miss)
    if len(samples)!=23040:
        raise ValueError('incomplete training')
    cols = list(zip(*samples,strict=True))
    a = []
    for i,x in enumerate(cols[:24]):
        a.append([Fraction(sum(map(int.__mul__,x,y))+240000*(i==j)) for j,y in enumerate(cols)])
    for i,row in enumerate(a):
        base = row[i]
        row[:] = [v/base for v in row]
        for j,other in enumerate(a):
            if i!=j:
                factor = other[i]
                other[:] = [x-factor*y for x,y in zip(other,row,strict=True)]
    return [[round(r[j]) for r in a] for j in range(24,33)]


def predict(panel,beta,errors):
    x = design(errors)
    weights = [max(10000,ht['dot'](v,x)-500000)**3 for v in beta]
    return ht['mix']([gh['norm'](v) for v in panel[:9]],weights)


def attempt(seed,family,world,prep,beta,gp2):
    data,initial,sources,visits,rare = prep
    selected = [] if world=='stable' else Random(f'ht-turn-{seed}').sample(W,2)
    final = dict(data[1])
    models = [{} for k in range(14)]
    logs = []
    for w in W:
        negative = tuple(-v for v in data[1][w])
        if w in selected:
            if world=='abrupt':
                final[w] = negative
            else:
                phase = 0
                while final[w]==data[1][w] or world=='novel' and final[w]==negative:
                    phase += 1
                    final[w] = ht['hl']['rules'](seed,family,phase)[w]
        contacts = ht['lessons'](data[1][w],final[w],visits[w],world)
        past,trace = [],[]
        def check(panel,x):
            new = predict(panel,beta,past)
            chosen = gh['label'](new,x)
            expected = contacts[len(past)][1]
            votes = [gh['label'](v,x) for v in panel]
            trace.append(ht['bits']([*votes,chosen,chosen==expected]))
            past.append([v^expected for v in votes])
        log,rows = ht['course'](initial[w],sources[w],contacts,gp2,check)
        logs.append([trace,*log[1:]])
        projected = rows[8]
        base = tuple(-z for z in rows[7])
        if sum(gh["label"](base,X[i])!=v for i,v in contacts[-4:])>2:
            projected = tuple(-v for v in projected)
        for m,v in zip(models,(*rows,projected,predict(rows,beta,past)),strict=True):
            m[w] = v
    goals = gp['predict'](final,data[-1])
    plans = [gp['predict'](m,data[-1]) for m in models]
    masks = [format(ht['bits'](a==b for a,b in zip(values,goals,strict=True)),'024x') for values in plans]
    size = len(wire(['gm-linear-1',sorted(models[-1].items())]))
    record = [seed,family,world,W.index(rare),ht['bits'](w in selected for w in W),logs,masks,size]
    return record,plans


def verify():
    raw = (HERE/'hx.json').read_bytes()
    source = (HERE/'ht.json').read_bytes()
    beta = regress(json.loads(source))
    saved = json.loads(raw)
    if beta!=saved['coefficients']:
        raise ValueError('different forecast fit')
    gp2 = ht['coefficients']()
    rows, checks = [],[]
    for family in ('nonuniform','sparse'):
        predictions = []
        for seed in range(25152,25216):
            prep = ht['prepare'](seed,family)
            for world in (*ht['WORLDS'],'novel'):
                record,plans = attempt(seed,family,world,prep,beta,gp2)
                if wire(saved['rows'][len(rows)])!=wire(record):
                    raise ValueError(f'wrong HX record {seed} {family} {world}')
                rows.append(record)
                predictions.append(plans)
        checks.append(digest(wire(predictions)))
    expected = dict(schema='vw-anticipate-1',published=0,base=ht['g']['BASE'],checks=checks,
                    arms=ht['ARMS']+['shortcut','forecast'],rows=rows,training=digest(source),coefficients=beta)
    if raw!=wire(expected)+b'\n':
        raise ValueError('different archive')


if __name__=='__main__':
    verify()
    print('HX verified 512 trials, 20480 predictions and 14 paths')
