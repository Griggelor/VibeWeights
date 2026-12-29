"""Paired clean and misleading prototype views on new FU groups."""
from dataclasses import astuple
import json
from pathlib import Path
from random import Random
import subprocess
import sys

if __name__ == '__main__' and sys.argv[1:]:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parent)]

from vibeweights.transfer11fv import Review
if __package__:
    from . import transfer11fu as fu
else:
    import transfer11fu as fu

fd, ek, require = fu.fd, fu.ek, fu.require
STARTS = range(113776,113800)
VIEWS = ('original','misleading')
ARMS = ('local','target','target_part','target_full','repeat','screen','repeat_part','swap','fv')
FIELDS = ('right','wrong','false','missing','old_missed','cost','gained','lost',
          'reviews','denied','reserved','read','bonuses','changed')


def distort(public, vectors):
    """Fault injection outside the learner. All partial anchors first look valid."""
    actor = Review(**public['pool'])
    altered = vectors.copy()
    valid = []
    for w,(y,n) in actor._anchors.items():
        if n == 2:
            p = actor.prototypes[y]
            if vectors[w] == vectors[p]:
                valid.append(w)
            altered[w] = vectors[p]
    w = min(valid)
    label = actor._anchors[w][0]
    foreign = min(y for y in actor.initial.labels if y!=label)
    altered[w] = vectors[actor.prototypes[foreign]]
    return altered


def prepare(public, plan, vectors, name):
    """Return one isolated session. No teacher, private labels or exam here."""
    if name not in ARMS:
        raise ValueError('unknown review strategy')
    if len(public['paid']) != fu.PREFIX:
        raise ValueError('invalid prefix')
    if name in ARMS[:4]:
        actor = fu.session(public, 'local' if name=='local' else 'target')
        mode = {'target_full':'full','target_part':'part'}.get(name)
        bonus, n = fu.hints(public,plan,vectors,mode) if mode else ({},0)
        return actor, bonus, n, n
    actor = Review(**public['pool'])
    for answer in public['paid']:
        actor.answer(actor.next_question(remaining=ek.LIMITS["bits"]-sum(fd.price(actor))),answer)
    screen = name in ('screen','fv','swap')
    use = name in ('repeat_part','fv','swap')
    keys = set(plan['local']) if use else set()
    reserved = set(actor._anchors) if screen or use else set()
    # Read only requested columns and only once per word per independent arm.
    words = keys | (set(actor.prototypes.values()) if keys or (screen and actor.candidates) else set())
    if screen:
        words.update(actor.candidates)
    rows = {w:fu.vector(vectors,w) for w in sorted(words)}
    bonus = actor.freeze(rows,keys,screen=screen,bonus=use)
    if name=='swap':
        order = list(bonus)
        Random(11051).shuffle(order)
        bonus = {w:bonus[v] for w,v in zip(bonus,order,strict=True)}
    return actor, bonus, len(reserved|keys), len(rows)


def teach(public, teacher, vectors, limits, *, probe=False):
    plan = fd.inventory(public)
    prefix = fd.prefix(public['pool'],lambda i,q:fd.reply(teacher,q))
    receipts = [astuple(r) for r in prefix.log]
    models, results = {}, {}
    for key, limit in limits.items():
        budget = 'calls' if key=='eleven' else key
        arms = {}
        for name in ARMS:
            actor, bonus, reserved, count = prepare(public,plan,vectors,name)
            calls = []
            def reply(q):
                calls.append(q.item)
                return fd.reply(teacher,q)
            raw,row = fu.continue_session(actor,reply,bonus,budget,max_calls=limit)
            require(row.pop('prefix')==receipts and row['path']==calls, 'unpaid answer')
            used, sent, received = row['price']
            require(used==len(calls)+4 and (sent+received if budget=='bits' else used)
                    <=ek.LIMITS[budget], 'wrong price')
            if not probe:
                require(used==limit and (not arms or row['price']==arms['local']['price']),
                        'unequal tuition')
            require(count<=reserved, 'excess read')
            if name in ('screen','repeat','repeat_part','swap','fv'):
                require(tuple(calls[:len(actor.schedule)])==actor.schedule,'missed review')
            models[row['model']] = raw.decode()
            arms[name] = dict(row,reserved=reserved,read=count,bonuses=sum(v>0 for v in bonus.values()),
                              hint=fd.digest(bonus))
        require(all(arms['swap'][k]==arms['fv'][k] for k in
                    ('reserved','read','reviews','denied','bonuses')), 'unmatched shuffle')
        results[key] = arms
    return dict(models=models,results=results)


def pair(public, teacher, vectors):
    views = (vectors,distort(public,vectors))
    primary = [teach(public,teacher,v,{'eleven':11}) for v in views]
    probes = [teach(public,teacher,v,dict.fromkeys(ek.LIMITS),probe=True) for v in views]
    limits = {b:min(t['results'][b][a]['price'][0] for t in probes for a in ARMS)
              for b in ek.LIMITS}
    for t,p,v in zip(primary,probes,views,strict=True):
        matched = teach(public,teacher,v,limits)
        t['models'].update(matched['models'])
        t['results'].update(matched['results'])
        t['exceptions'] = {}
        for b in ek.LIMITS:
            differing = {}
            for a,r in p['results'][b].items():
                actual = matched['results'][b][a]
                require(r['path'][:limits[b]-4]==actual['path'], 'changed paid prefix')
                if r['price'][0]==limits[b]:
                    require(r==actual,'changed matched arm')
                else:
                    differing[a] = r
                    t['models'][r['model']] = p['models'][r['model']]
            if differing:
                t['exceptions'][b] = differing
    return primary


def cohort(starts):
    materials = [fu.group(i) for i in starts]
    jobs = [[p,t,v] for p,t,v,_ in materials]
    trained = subprocess.check_output(
        [sys.executable,'-I','-B','-W','error',str(Path(__file__).resolve()),'teach'],
        input=ek.packed(jobs), timeout=240)
    trained = json.loads(trained)
    exams = [e for p,t,v,e in materials for _ in VIEWS]
    del jobs,materials
    results = fu.fo.worker('assess',{str(i):[e,t['models']] for i,(e,t)
                            in enumerate(zip(exams,trained,strict=True))})
    report = []
    for i,(e,t) in enumerate(zip(exams,trained,strict=True)):
        outputs = results[str(i)]
        budgets = {}
        for b,arms in t['results'].items():
            ref = arms['local']
            baseline = fu.fo.solved(e,outputs[ref['model']]['predictions'])
            metrics = {}
            for name,row in arms.items():
                out = outputs[row['model']]
                solved = fu.fo.solved(e,out['predictions'])
                changed = sum(a!=z for a,z in zip(row['path'],ref['path'],strict=True))
                v = dict(row,**out['score'],gained=len(solved-baseline),
                         lost=len(baseline-solved),changed=changed)
                metrics[name] = [v[k] for k in FIELDS]
            budgets[b] = dict(price=ref['price'],metrics=metrics,
                              distinct=arms['fv']['hint']!=arms['swap']['hint'])
        if i%2:
            for b in budgets:
                for a in ('local','target','repeat','repeat_part'):
                    require(t['results'][b][a]==trained[i-1]['results'][b][a], 'leaked view')
        exceptions = {b:{a:[row['price'],*[outputs[row['model']]['score'][k]
                            for k in FIELDS[:6]]] for a,row in differing.items()}
                      for b,differing in t['exceptions'].items()}
        report.append(dict(start=starts[i//2],view=VIEWS[i%2],budgets=budgets,exceptions=exceptions,
                           audit=fd.digest([e,t['results'],outputs])))
    return report


def totals(groups,view,b):
    rows = [g['budgets'][b] for g in groups if g['view']==view]
    scores = {a:dict(zip(FIELDS,map(sum,zip(*(r['metrics'][a] for r in rows),strict=True)),
                         strict=True)) for a in ARMS}
    fv, full = scores['fv'], scores['target_full']
    passed = (not any(fv[k] for k in ('old_missed','wrong','false','lost'))
              and fv['right']>scores['local']['right'] and fv['cost']<=full['cost']
              and fv['read']*2<=full['read']
              and all(fv['cost']<scores[a]['cost'] for a in ('local','target_part','repeat','swap')))
    return dict(arms=scores,passed=passed)


def report():
    groups = cohort(STARTS)
    results = {v:{b:totals(groups,v,b) for b in ('eleven',*ek.LIMITS)} for v in VIEWS}
    # Repeated eleven-contact rows share the exact same evidence.
    for g in groups:
        rows = g['budgets']
        for b in ek.LIMITS:
            if rows[b]==rows['eleven']:
                rows[b] = 'eleven'
        if isinstance(rows['bits'],dict) and rows['calls']==rows['bits']:
            rows['calls'] = 'bits'
    return dict(schema='vw-fv-1',fields=FIELDS,groups=groups,totals=results,
                eligible=False, primary_passed=all(t['eleven']['passed'] for t in results.values()),
                native_read=False,published=0)


if __name__ == '__main__':
    data = report() if len(sys.argv)==1 else [t for row in json.load(sys.stdin) for t in pair(*row)]
    sys.stdout.buffer.write(ek.packed(data)+b'\n')
