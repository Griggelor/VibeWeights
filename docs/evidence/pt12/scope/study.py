"""Frozen scope experiment. No test cases enter probe selection or fitting."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile

import stream
import reference
from vibeweights import scope12 as s, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent
LIMITS = stream.LIMITS


def student():
    raw = (ROOT.parent/'intent'/'vetted.json').read_bytes().strip()
    bank = list(l.load(raw)[0].values())
    if len(bank)!=16 or bank[1]!=e.seed()[1]:
        raise ValueError('wrong N26')
    return bank


def pick(policy,learner,limit,turn,rng):
    hist,used = learner.history,learner.blocked
    if policy=='active':
        return s.choose(limit,hist,used)
    if policy=='spread':
        return s.choose(limit,hist,used,focus=False)
    if policy=='reference':
        return reference.choose(limit,hist,used)
    if policy=='fixed':
        edge = max((v for v in LIMITS if v<limit),default=6)
        position = limit if turn<2 else (edge+limit)//2
        for offset in range(4):
            x = s.axis_pair(turn%2,position,2+(turn//2+offset)%4)
            if x not in used:
                return x
        raise ValueError('fixed point unavailable')
    if policy.startswith('random'):
        for _ in range(200):
            x = s.axis_pair(rng.randrange(2),rng.randint(6,limit),rng.randint(2,5))
            if x not in used:
                return x
    raise ValueError('bad selection')


def episode(parent,oracle,policy,fault='',*,log=False):
    a = s.Apprentice(parent)
    rng = Random(5230+int(policy[6:]) if policy.startswith('random') else 5230)
    course = []
    calls = bits = useful = 0
    observed = set()
    for limit in LIMITS:
        errors = 0
        for j in range(4):
            x = pick(policy.split('+')[0],a,limit,j,rng)
            if x in observed or max(x)>limit:
                raise ValueError('overlap or future input')
            observed.add(x)
            predicted = a.model.predict(parent,x)
            y = oracle(x)
            calls += 1
            if fault=='noise' and calls%7==0:
                y += 1+(calls%3)
            errors += int(y!=predicted)
            a.offer(x,y)
        ballots = a.propose(limit,bounded=policy.partition('+')[2])
        answers = []
        for token,x,guess in ballots:
            if x in observed or not 2<=min(x)<=5 or not 6<=max(x)<=limit:
                raise ValueError('invalid validation')
            observed.add(x)
            bit = guess==oracle(x)
            bits += 1
            if fault=='missing' and bits%5==0:
                bit = None
            if fault=='flip' and bits%5==0:
                bit = not bit
            answers.append((token,bit))
            useful += int(bit is not None)
        for token,bit in reversed(answers):
            accepted = a.reply(token,bit)
        if type(accepted) is not bool:
            raise ValueError('unsettled trial')
        course.append(dict(model=json.loads(a.model.dump()),signals=errors,accepted=accepted))
    if (calls,bits,len(observed))!=(24,12,36):
        raise ValueError('budget drift')
    return dict(course=course,calls=calls,bits=useful,history=a.history if log else None)


def detached(parent,models,inputs):
    # Execute every unique model in a new interpreter without the teacher or test code.
    code = """import json,sys
sys.path.insert(0,'.')
from vibeweights import scope12 as s
parent,models,inputs = json.load(sys.stdin)
out = []
for raw,rows in zip(models,inputs,strict=True):
    model = s.Model.load(s.e.encode(raw),parent)
    out.append([model.predict(parent,x) for x in rows])
print(json.dumps(out))
"""
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)/'vibeweights'
        path.mkdir()
        (path/'__init__.py').write_text('')
        for module in (s,e,e.splice12):
            shutil.copyfile(module.__file__,path/Path(module.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
                           cwd=work,input=e.encode([parent,models,inputs]),capture_output=True,timeout=90)
        if p.returncode:
            raise ValueError(p.stderr.decode()[-800:])
    return json.loads(p.stdout)


def measure(seed,methods):
    parent = student()[1]
    cases = stream.cases(seed)
    baseline = json.loads(s.Model(e.digest(parent),32,32).dump())
    paths = {}
    for name in methods:
        method,_,fault = name.partition('/')
        if method=='parent':
            paths[name] = [dict(course=[dict(model=baseline,signals=0,accepted=False)]*len(LIMITS),
                                calls=0,bits=0) for _ in cases]
        else:
            paths[name] = [episode(parent,case.value,method,fault) for case in cases]
    # Answer keys, kinds and usage inputs are accessed only after all paths have settled.
    streams = [[case.live(j) for j in range(len(LIMITS))]+[case.exam()] for case in cases]
    unique = {}
    for runs in paths.values():
        for run,stages in zip(runs,streams,strict=True):
            for r,xs in zip(run['course']+[run['course'][-1]],stages,strict=True):
                key = e.digest(r['model'])
                if key not in unique:
                    unique[key] = (r['model'],set())
                unique[key][1].update(xs)
    inputs = [sorted(rows) for _,rows in unique.values()]
    answers = detached(parent,[m for m,_ in unique.values()],inputs)
    cache = {k:dict(zip(rows,ys,strict=True)) for k,rows,ys in zip(unique,inputs,answers,strict=True)}
    def metrics(case,stages,run):
        def counts(model,xs):
            actual = cache[e.digest(model)]
            wrong = harm = missed = exceptions = 0
            for x in xs:
                expected = case.value(x)
                initial = x[0]*x[1]
                if max(x)<=32 and actual[x]!=initial:
                    raise ValueError('damaged protected region')
                wrong += int(actual[x]!=expected)
                harm += int(expected==initial and actual[x]!=initial)
                missed += int(expected!=initial and actual[x]==initial)
                exceptions += int(expected!=initial)
            return [wrong,harm,missed,exceptions]
        course = run['course']
        live = [counts(r['model'],xs) for r,xs in zip(course,stages[:-1],strict=True)]
        exam = counts(course[-1]['model'],stages[-1])
        return dict(kind=case.kind,live=sum(v[0] for v in live),harm=sum(v[1] for v in live),
                    missed=sum(v[2] for v in live),exceptions=sum(v[3] for v in live),
                    end=exam[0],end_harm=exam[1],end_miss=exam[2],end_exceptions=exam[3],
                    exact=int(exam[0]==0),signals=sum(r['signals'] for r in course),
                    calls=run['calls'],bits=run['bits'],stages=[r[0] for r in live],
                    final=course[-1]['model']['model'])
    results = {}
    for name,runs in paths.items():
        rows = [metrics(c,stages,r) for c,stages,r in zip(cases,streams,runs,strict=True)]
        total = {k:sum(r[k] for r in rows) for k,v in rows[0].items() if type(v) is int}
        total['plain_damage'] = sum(r['live']+r['end'] for r in rows if r['kind']=='plain')
        results[name] = dict(total=total,rows=rows)
        print(name,*[total[k] for k in ('live','end','harm','end_harm','exact','plain_damage')])
    return results


def methods():
    return ['parent','fixed','reference','spread','active']+['random'+str(k) for k in range(8)]+[
            name+'/'+fault for name in ['active','reference','fixed'] for fault in ('noise','flip','missing')]


if __name__=='__main__':
    seed = int(sys.argv[1])
    raw = e.encode(measure(seed,methods()))+b'\n'
    path = ROOT/('result-'+str(seed)+'.json')
    if sys.argv[2:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
