"""Independent FX chronology and reserve accounting, standard library only."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
from random import Random

REPORT = '402e3612ce56273199cd9c5eccd5fbf05fe212c86fd4589392a9b95e590c3782'
MODEL = '97e12ba5cb7ddeb13340ce3c0a55726294e75f6d0b4de1e0b51550a695790c6b'


def reconstructed():
    # Coordinates are empirical frequency rank. Ties use canonical world and
    # channel index. No names, teacher, learnt decisions or test observations.
    total = [0]*8
    tails = [[0]*8 for _ in range(4)]
    for seed in range(496,528):
        layout = Random(100000*seed+12)
        worlds = list(range(4))
        layout.shuffle(worlds)
        preferred = {w:layout.randrange(2) for w in worlds}
        prior = [1]*8
        for epoch in range(20):
            rng = Random(100000*seed+100*epoch+5)
            for w in rng.choices(worlds, [10,5,2,1], k=32):
                prior[2*w+(preferred[w] ^ (rng.random()>=.8))] += 1
        ranks = sorted(range(8),key=lambda j:-prior[j])
        kinds = ['stable','abrupt','gradual','temporary']*4
        Random('FR-order-'+str(seed)).shuffle(kinds)
        for index,kind in enumerate(kinds):
            stream = Random(f'FR-world-{seed}-{index}')
            onset, length = stream.randint(4,10),stream.randint(3,6)
            states, bucket = [(prior,1.)], None
            for epoch in range(20):
                block = [0]*8
                elapsed = epoch-onset
                chance = {'stable':0,'abrupt':elapsed>=0,'temporary':0<=elapsed<length,
                          'gradual':max(0,min(1,(elapsed+1)/length))}[kind]
                for _ in range(32):
                    changed = stream.random()<chance
                    w = stream.choices(worlds,[1,2,5,10] if changed else [10,5,2,1])[0]
                    j = 2*w+(preferred[w] ^ changed ^ (stream.random()>=.8))
                    stream.randrange(20)
                    block[j] += 1
                for i,j in enumerate(ranks):
                    total[i] += block[j]
                    if bucket is not None:
                        tails[bucket][i] += block[j]
                if bucket is not None:
                    continue
                # Probability domain, rising factorials. Hazard odds are 1:9.
                updated = []
                for counts,p in states+[([1]*8,1/9)]:
                    a = prod(prod(range(x,x+n)) for x,n in zip(counts,block))
                    b = prod(range(sum(counts),sum(counts)+32))
                    updated.append(([x+n for x,n in zip(counts,block)], p*(a/b)))
                z = sum(p for _,p in updated)
                states = [(c,p/z) for c,p in updated]
                if epoch==10 or states[0][1]<.5:
                    post = [sum(p*c[i]/sum(c) for c,p in states) for i in range(8)]
                    distance = sum(abs(y-x/648) for x,y in zip(prior,post))
                    bucket = min(3,int(2*distance))
    return dict(schema='vw-fx-1',total=total,tails=tails)


def need(ok):
    if not ok:
        raise ValueError('inconsistent FX evidence')


def bound_gain(model):
    # For any fixed first bundle, every delayed purchase of nonnegative
    # marginal value is bounded by the best immediate residual bundle
    # times this bucket's largest share of its topic total. Summing the
    # bounds is valid even if different actions win in every bucket.
    factors = [max(Fraction(n,t) for n,t in zip(row,model['total'],strict=True))
               for row in model['tails']]
    need(sum(factors)<1)
    return dict(bucket_maxima=list(map(float,factors)),upper=float(sum(factors)))


def verify(data):
    import verify_fr as fr
    names = ['learned','immediate','half',*fr.ARMS]
    need(data['fields']==fr.FIELDS and data['model']==fr.MODELS and data['forecast']==MODEL)
    need(data['schema']=='vw-fx-1' and type(data['published']) is int and data['published']==0)
    need(len(data['starts'])==32 and len(data['reserve'])==512 and set(data['profiles'])==set(fr.KINDS))
    exceptions, rare, ledgers = [],Counter(),{k:Counter() for k in fr.KINDS}

    def check(rows,n,sparse,ledger):
        need(set(rows)==set(names))
        fr.validate_rows({a:rows[a] for a in fr.ARMS},n,sparse)
        # Reuse the FR accounting invariants except its half-budget ceiling.
        for a in names[:3]:
            row = rows[a]
            need(len(row)==15 and all(type(x) is int and x>=0 for x in row))
            right,wrong,blank,lost,r,w,b,cost,missing,own,teach,delay,changes,old,bad = row
            need(right+wrong+blank==640*n and r+w+b==sparse and r<=right and w<=wrong and b<=blank)
            need(lost<=old and old-lost<=right and right+wrong<=old+bad and row[13:]==rows['fk'][13:])
            need(cost==ledger['paid']==rows['fk'][7] and missing+teach<=cost and own+2*teach<=cost)
            need(delay==ledger[a] and changes<=min(delay,n))
        if not ledger['learned']:
            need(rows['learned']==rows['immediate'])

    for i,entry in enumerate(data['starts']):
        seed = 528+i
        need(entry['seed']==seed and len(entry['events'])==16)
        kinds = fr.KINDS*4
        Random('FR-order-'+str(seed)).shuffle(kinds)
        ledger,sparse = Counter(),0
        for j,k in enumerate(kinds):
            event,n = fr.simulate(seed,j,k)
            # Teacher-plan fallback isn't derivable from usage. Bind its
            # one occurrence to the independently replayed FA history.
            event[4] = int((seed,j)==(555,14))
            need(fr.wire(entry['events'][j])==fr.wire(event))
            sparse += n
            rare[k] += n
            price,learned,half = data['reserve'][i*16+j]
            need(all(type(v) is int for v in (price,learned,half)) and 0<=learned<=price<=6)
            need(max(0,price//2-1)<=half<=price//2)
            if learned:
                exceptions.append([seed,j,event[3],price,learned,half])
            for box in (ledger,ledgers[k]):
                box.update(paid=price,learned=learned,half=half)
        check(entry['arms'],16,sparse,ledger)
    need(exceptions==[[536,14,5,6,1,3],[555,14,7,6,1,2]])
    for k in fr.KINDS:
        check(data['profiles'][k],128,rare[k],ledgers[k])
    comparisons,totals = {},{}
    for a in names:
        counts = list(map(sum,zip(*(s['arms'][a] for s in data['starts']),strict=True)))
        need(counts==list(map(sum,zip(*(r[a] for r in data['profiles'].values()),strict=True))))
        totals[a] = [counts[0]-p*counts[1] for p in (2,4,8)]
        if a!='learned':
            d = [r['learned'][0]-r[a][0]-4*(r['learned'][1]-r[a][1])
                 for r in (s['arms'] for s in data['starts'])]
            comparisons[a] = [sum(d),sum(sorted(d)[:-2]),sum(x>0 for x in d),sum(x<0 for x in d)]
    need(fr.wire(comparisons)==fr.wire(data['comparisons']))
    need(comparisons['immediate']==[-4,-4,0,1] and data['passed'] is False)
    return dict(reserved=exceptions,net_2_4_8=totals,passed=False)


def main():
    import verify_fr as fr
    root = Path(__file__).parent
    fr.check_models(fr.bound((root/'models.json').read_bytes(),fr.MODELS))
    raw = (root/'forecast.json').read_bytes()
    need(sha256(raw).hexdigest()==MODEL)
    model = reconstructed()
    need(fr.wire(model)==raw)
    report = fr.bound((root/'reserve11fx.json').read_bytes(),REPORT)
    result = verify(report)
    probes = [(('forecast',),'0'*64),(('schema',),'vw-fr-1'),(('published',),False),
              (('passed',),True),(('reserve',142,1),0),(('reserve',446,1),0),
              (('reserve',0,2),1),(('reserve',0,0),5),(('starts',27,'events',14,4),0),
              (('starts',8,'events',14,3),6),(('starts',0,'arms','learned',7),95),
              (('starts',1,'arms','half',11),0),(('profiles','abrupt','learned',12),0),
              (('comparisons','immediate',0),0)]
    count = fr.mutations(verify,report,probes)
    count += fr.mutations(lambda x:need(fr.wire(x)==raw),model,[
        (('total',0),0),(('tails',0,0),0),(('tails',3,7),0)])
    result.update(bound_gain(model),mutations=count,training=sum(model['total']))
    print(fr.wire(result).decode())


if __name__=='__main__':
    main()
