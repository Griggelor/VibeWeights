"""Standard-library audit of FR. Recreate traffic, not the underlying FA councils.

The archive contains start and profile margins, not individual paid decisions.
Check those margins against each other. Check original bytes separately.
"""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite, prod
from pathlib import Path
from random import Random

REPORT = '01084d96d94925276adae10b5ae7abfe63f95c483dc4dafde75195aae084e02d'
MODELS = '2bd47061e621fb55082cf1ea6c072a55ad23fd73776c5f52c25282dd08c4c685'
ARMS = 'adaptive direct count clock early split joint fk'.split()
FIELDS = ('right wrong open lost rare_right rare_wrong rare_open paid missing '
          'own teach delayed changed before_right before_wrong').split()
KINDS = 'stable abrupt gradual temporary'.split()


def need(ok, what):
    if not ok:
        raise ValueError('FR: '+what)


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def bound(raw, expected):
    need(sha256(raw).hexdigest() == expected, 'archive digest')
    obj = json.loads(raw)
    need(wire(obj)+b'\n' == raw, 'canonical JSON')
    return obj


def check_models(models):
    need(set(models) == set('fa fe fk factors observations previous_cost schema'.split())
         and models['schema']=='vw-fr-fit-1', 'training schema')
    fa, fk, factors = (json.loads(models[k]) for k in ('fa','fk','factors'))
    need(fa['schema']=='vw-fa-1' and fk['schema']=='vw-fk-1'
         and factors['schema']=='vw-fr-1', 'model schemas')
    need(fa['samples']==[694,220,177] and models['observations']==[sum(fa['samples']),576]
         and models['previous_cost']==[fa['samples'][1]+2*fa['samples'][2],576,4455],
         'training ledger')
    for rows, height, width in [(fa['weights'],3,12), (fk['weights'],3,16),
                                ([models['fe']],1,10), *[(r,2,n) for r,n in
                                zip(factors['rates'], (12,12,12,10), strict=True)]]:
        need(len(rows)==height and all(len(r)==width and all(
            type(x) is float and isfinite(x) for x in r) for r in rows), 'model shape')
    # Keeping an existing answer has availability one. FA penalizes its
    # intercept, FR does not, so their correctness weights need not agree.
    need(factors['rates'][0][0] == [1.]+[0.]*11, 'keep availability')


def advance(paths, block):
    # Independent probability-domain calculation with rising factorials,
    # including a new, uninformative segment at each period boundary.
    updated = []
    for counts, mass in paths + [([1]*8, 1/9)]:
        numerator = prod(prod(range(a,a+n)) for a,n in zip(counts,block))
        denominator = prod(range(sum(counts),sum(counts)+32))
        updated.append(([a+n for a,n in zip(counts,block)], mass*(numerator/denominator)))
    total = sum(p for _,p in updated)
    return [(v,p/total) for v,p in updated]


@lru_cache(maxsize=32)
def history(seed):
    # Index by frequency rank and deviation from the preferred channel.
    # This permutation removes the need to know any real topic names.
    counts = [1]*8
    for t in range(20):
        rng = Random(100000*seed + 100*t + 5)
        for rank in rng.choices(range(4), [10,5,2,1], k=32):
            counts[2*rank+(rng.random()>=.8)] += 1
    return counts


@lru_cache(maxsize=512)
def simulate(seed, index, kind):
    rng = Random(f'FR-world-{seed}-{index}')
    onset, duration = rng.randint(4,10), rng.randint(3,6)
    paths, alarm, hits = [(history(seed),1.)], None, Counter()
    for t in range(20):
        progress = t-onset
        fraction = {'stable':0, 'abrupt':progress>=0, 'temporary':0<=progress<duration,
                    'gradual':max(0,min(1,(progress+1)/duration))}[kind]
        block = [0]*8
        for _ in range(32):
            flip = rng.random() < fraction
            rank = rng.choices(range(4), [1,2,5,10] if flip else [10,5,2,1])[0]
            key = 2*rank + (flip != (rng.random()>=.8))
            block[key] += 1
            hits[key,rng.randrange(20)] += 1
        if alarm is None:
            paths = advance(paths, block)
            if paths[0][1] < .5:
                alarm = t+1
    event = [kind, None if kind=='stable' else onset, alarm, min(alarm or 11,11), 0]
    return event, sum(n for n in hits.values() if n <= 2)


def validate_rows(rows, runs, rare):
    need(set(rows)==set(ARMS), 'comparison arms')
    base = rows['adaptive']
    for name,row in rows.items():
        need(len(row)==len(FIELDS) and all(type(v) is int and v>=0 for v in row), 'counts')
        right,wrong,blank,lost,r,w,b,cost,missing,own,teach,delay,changes,old,bad = row
        need(right+wrong+blank==640*runs and r+w+b==rare
             and r<=right and w<=wrong and b<=blank, 'traffic totals')
        need(lost<=old and old-lost<=right and right+wrong<=old+bad<=640*runs
             and row[13:]==base[13:], 'prior applications')
        need(cost==base[7]<=6*runs and missing+teach<=cost and own+2*teach<=cost,
             'purchase accounting')
        need(changes<=min(delay,runs) and 2*delay<=cost, 'reserve')
        if name in ('early','split','joint','fk'):
            need(not delay, 'unexpected delay')
        if name in ('clock','count'):
            need(delay==base[11], 'different first stage')


def verify(report):
    need(set(report)==set('schema model published starts fields profiles comparisons passed'.split())
         and report['schema']=='vw-fr-1' and report['fields']==FIELDS
         and report['model']==MODELS and type(report['published']) is int
         and report['published']==0, 'report contract')
    starts, profiles = report['starts'], report['profiles']
    need(len(starts)==32 and set(profiles)==set(KINDS), 'sample size')
    by_kind, alarms = Counter(), {k:Counter() for k in KINDS}
    for seed, batch in enumerate(starts,496):
        need(type(batch['seed']) is int and batch['seed']==seed, 'start sequence')
        order = KINDS*4
        Random('FR-order-'+str(seed)).shuffle(order)
        rare = 0
        for i,kind in enumerate(order):
            event,n = simulate(seed,i,kind)
            need(len(batch['events'])==16 and wire(batch['events'][i])==wire(event), 'event')
            rare += n
            by_kind[kind] += n
            _,onset,alarm,release,_ = event
            stats = alarms[kind]
            if alarm is not None and (onset is None or alarm<=onset):
                stats['false'] += 1
            if onset is not None:
                if alarm is None or alarm<=onset:
                    stats['unobserved'] += 1
                else:
                    stats['detected'] += 1
                    stats['delay_sum'] += alarm-onset
                    stats['after_release'] += int(alarm>release)
        validate_rows(batch['arms'],16,rare)
    for k in KINDS:
        validate_rows(profiles[k],128,by_kind[k])
    totals, comparisons = {}, {}
    for arm in ARMS:
        data = [s['arms'][arm] for s in starts]
        total = list(map(sum,zip(*data,strict=True)))
        need(total==list(map(sum,zip(*(profiles[k][arm] for k in KINDS),strict=True))),
             'start/profile margins')
        totals[arm] = dict(counts=total, net_2_4_8=[total[0]-p*total[1] for p in (2,4,8)])
        if arm!='adaptive':
            delta = [s['arms']['adaptive'][0]-row[0]+4*(row[1]-s['arms']['adaptive'][1])
                     for s,row in zip(starts,data)]
            comparisons[arm] = [sum(delta),sum(delta)-sum(sorted(delta,reverse=True)[:2]),
                                sum(d>0 for d in delta),sum(d<0 for d in delta)]
    need(wire(report['comparisons'])==wire(comparisons), 'start comparisons')
    passed = all(min(gain,trim,wins-losses)>0 for gain,trim,wins,losses in comparisons.values())
    need(report['passed'] is passed, 'conclusion')
    return dict(totals=totals, alarms=alarms, passed=passed, comparisons=comparisons)


def mutations(check, obj, probes):
    for path, replacement in probes:
        copy = deepcopy(obj)
        node = copy
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = replacement
        try:
            check(copy)
        except ValueError:
            continue
        raise ArithmeticError(f'accepted mutation at {path}')
    return len(probes)


def main():
    report_raw = Path(__file__).with_name('demand11fr.json').read_bytes()
    model_raw = Path(__file__).with_name('models.json').read_bytes()
    models = bound(model_raw, MODELS)
    check_models(models)
    report = bound(report_raw, REPORT)
    result = verify(report)
    # Exercise semantic checks directly, bypassing the initial file digests.
    probes = [(('published',),False), (('passed',),True), (('fields',0),'wrong'),
              (('model',),'0'*64), (('starts',2,'seed'),496),
              (('comparisons','direct',1),0), (('profiles','abrupt','adaptive',8),1),
              (('starts',0,'arms','clock',11),0), (('starts',0,'arms','direct',7),90),
              (('starts',0,'arms','fk',3),10000), (('starts',0,'arms','early',4),0),
              (('starts',0,'arms','joint',1),True), (('starts',0,'arms','split',13),0)]
    probes.extend((('starts',0,'events',0,i),x) for i,x in enumerate(['stable',4,8,11,1]))
    count = mutations(verify,report,probes)
    altered = json.loads(models['factors'])
    altered['rates'][0][0][0] = 0.
    count += mutations(check_models,models,[(('schema',),'vw-fr-1'),(('fe',0),False),
                        (('observations',0),0), (('previous_cost',2),0),
                        (('factors',),wire(altered).decode()), (('fk',),models['fa'])])
    for raw,digest in ((report_raw,REPORT),(model_raw,MODELS)):
        try:
            bound(raw+b' ',digest)
        except ValueError:
            count += 1
        else:
            raise ArithmeticError('digest bypass')
    result.update(mutations=count, starts=32, episodes=512, training=models['previous_cost'])
    print(wire(result).decode())


if __name__ == '__main__':
    main()
