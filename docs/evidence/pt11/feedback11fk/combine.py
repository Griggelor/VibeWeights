"""Post-hoc arithmetic on pinned FN2 and FO reports, no model invocation."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

INPUTS = {'native11fn2.json':'aab700464f106f3d7fdf209be57ae994cce22a70927d1f4c5d183845d3451247',
          'anchor11fo.json':'288585ef2598a355ed8afe2f759547d6282855e284dacfd48a46a9cd5187d28c'}
PANELS = ('markt','atelier','hafen')
SCORES = ('right','wrong','missing','false','abstained','old_missed','cost')
METHODS = ('local','fn2','combined')


def packed(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(x):
    return sha256(packed(x)).hexdigest()


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def sources():
    for name,pin in INPUTS.items():
        raw = Path(__file__).with_name(name).read_bytes()
        require(sha256(raw).hexdigest()==pin,'archive')
        yield json.loads(raw)


def assess(panel,record):
    out = panel['outputs'][record['model']]
    old,answers = out['predictions']
    exam = panel['exam']
    require(len(old)==9 and len(answers)==51,'coverage')
    previous = sum(y!=p for (_,y),p in zip(exam['old'],old,strict=True))
    solved = set()
    wrong = false = missing = abstained = 0
    for i,((_,label,kind),p) in enumerate(zip(exam['reserve'],answers,strict=True)):
        if kind=='novel':
            if p==label:
                solved.add(i)
            elif p is None:
                missing += 1
            else:
                wrong += 1
        elif p is None:
            abstained += 1
        else:
            false += 1
    score = dict(right=len(solved),wrong=wrong,false=false,abstained=abstained,old_missed=previous,
                 missing=missing,cost=missing+5*wrong+4*false,pin=digest(answers))
    require(len(solved)+wrong+missing==36 and false+abstained==15,'coverage')
    require(all(out['score'][k]==v for k,v in score.items()),'FO score')
    return score,solved


def check_price(record,price):
    log = record['log']
    sent,received = (sum(r[i] for r in log) for i in (2,3))
    require(dict(sent=sent,received=received,bits=sent+received,calls=len(log))==price
            and record['bits']==sent+received and record['calls']==len(log),'price')


def join(native,anchor,p,b):
    fn = native['panels'][p]
    plan = native['choices']['panels'][p]
    fo = anchor['panels'][p]
    require(digest(fo['exam'])==fn['exam'],'exam')
    require(plan['plan']==fn['plan'],'plan')
    budget = fn['budgets'][b]
    arms = fo['budgets'][b]
    local,target = arms['local'],arms['target']
    prefix = local['log'][:4]
    require(len(prefix)==4 and prefix==target['log'][:4],'prefix')
    require(digest(dict(pool=fo['pool'],paid=[r[1] for r in prefix]))==plan['public'],'public')
    price = budget['price']
    require(price==budget['forecast_price'] and price[b]<=(144 if b=='bits' else 12),'budget')
    check_price(local,price)
    check_price(target,price)
    baseline = budget['arms']['none']
    require(baseline['path']==digest([digest(r[0][1]) for r in local['log'][4:]]),'path')
    require(baseline['model']==local['model'],'model')
    base,solved = assess(fo,local)
    require(baseline['pin']==base['pin'],'answers')
    require(all(baseline[k]==base[k] for k in SCORES),'local score')
    revised,after = assess(fo,target)
    require(sorted(after-solved)==target['gained'] and sorted(solved-after)==target['lost'],'delta')
    action = plan['budgets'][b]['decision']['action']
    require(action==('subset' if p=='markt' else 'none'),'selection')
    chosen = budget['arms'][action]
    size = fn['reads']['part']['bytes_read'] if action=='subset' else 0
    require(size==(2176*fn['reads']['part']['rows'] if action=='subset' else 0),'read cost')

    def result(row,model,gained,lost,payload,reviews):
        require(row['right']==base['right']+gained-lost and row['right']+row['missing']+row['wrong']==36
                and row['false']+row['abstained']==15 and row['cost']==row['missing']+5*row['wrong']+4*row['false'],
                'accounting')
        return dict({k:row[k] for k in SCORES},model=model,pin=row['pin'],gained=gained,lost=lost,
                    payload=payload,reviews=reviews)

    current = result(chosen,chosen['model'],chosen['gained'],chosen['lost'],size,0)
    if action=='subset':
        merged = current
    else:
        merged = result(revised,target['model'],len(after-solved),len(solved-after),0,
                        sum(r[4] is not None for r in target['log']))
    return dict(public=plan['public'],exam=fn['exam'],path=baseline['path'],prefix=digest(prefix),
                price=price,source='FN2.subset' if action=='subset' else 'FO.target',
                local=result(base,local['model'],0,0,0,0),fn2=current,combined=merged)


def combine(native,anchor):
    require(set(native['panels'])==set(PANELS)==set(native['choices']['panels'])
            and set(PANELS)<=set(anchor['panels']),'panels')
    budgets = {}
    for b in ('bits','calls'):
        rows = {p:join(native,anchor,p,b) for p in PANELS}
        totals = {a:{k:sum(r[a][k] for r in rows.values())
                     for k in (*SCORES,'gained','lost','payload','reviews')} for a in METHODS}
        price = {k:sum(r['price'][k] for r in rows.values()) for k in ('calls','bits','sent','received')}
        new = totals['combined']
        prior = native['summary'][b]
        require(prior['chosen']==totals['fn2']['right'] and prior['none']==totals['local']['right'],'FN2 totals')
        intact = new['right']>=prior['chosen'] and new['right']>prior['none']
        safe = new['wrong']==new['false']==new['old_missed']==0
        budgets[b] = dict(panels=rows,totals=totals,price=price,intact=intact,safe=safe,passes=intact and safe)
    return dict(schema='vw-fp-1',inputs=INPUTS,budgets=budgets,native_read=False,published=0,
                passes=all(r['passes'] for r in budgets.values()))


def verify(data):
    require(packed(combine(*sources()))==packed(data),'report')


def faults(data):
    verify(data)
    original,anchors = sources()
    cases = [('exam', 'panel'),('public','pool'),('price','sent'),('prefix','answer'),
             ('path','tail'),('model','model'),('answers','pin'),('selection','action'),
             ('delta','gain'),('budget','cost'),('FO score','prediction')]
    for expected,kind in cases:
        n,f = deepcopy(original),deepcopy(anchors)
        panel = f['panels']['atelier']
        local = n['panels']['atelier']['budgets']['bits']
        target = panel['budgets']['bits']['target']
        if kind=='panel':
            f['panels']['atelier'] = f['panels']['hafen']
        elif kind=='pool':
            panel['pool']['offers'].pop()
        elif kind=='sent':
            target['log'][4][2] += 1
        elif kind=='answer':
            target['log'][0][1] = 'modified'
        elif kind=='tail':
            panel['budgets']['bits']['local']['log'][4][0][1] = 'modified'
        elif kind in ('model','pin'):
            local['arms']['none'][kind] = '0'*64
        elif kind=='action':
            n['choices']['panels']['atelier']['budgets']['bits']['decision']['action'] = 'subset'
        elif kind=='gain':
            target['gained'].append(99)
        elif kind=='cost':
            local['forecast_price']['calls'] += 1
        else:
            panel['outputs'][target['model']]['predictions'][1][0] = 'modified'
        try:
            combine(n,f)
        except ValueError as exc:
            if str(exc)==expected:
                continue
            raise
        raise ArithmeticError('missed '+kind)
    for k in ('right','lost','false','old_missed','payload','cost'):
        broken = deepcopy(data)
        broken['budgets']['calls']['totals']['combined'][k] += 1
        try:
            verify(broken)
        except ValueError:
            continue
        raise ArithmeticError('missed '+k)
    return len(cases)+6


if __name__=='__main__':
    sys.stdout.buffer.write(packed(combine(*sources()))+b'\n')
