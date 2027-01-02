"""Replayed open-set lessons. Evaluator owns the task IDs and correct answers."""
from collections import Counter
import itertools
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile

import judge
import prompts
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent
PRICE = dict(qwen=1,phi=3,granite=1,gemma=2)
ORDER = tuple(PRICE)
OLD = (0,1,8,9)
TASKS = tuple(range(len(prompts.LESSONS)))


def read():
    result = {}
    manifest = json.loads((ROOT/'captures.json').read_bytes())
    for name in ORDER:
        raw = (ROOT/(name+'.json')).read_bytes()
        data = json.loads(raw)
        ref = json.loads((ROOT.parent/'growth'/(name+'.json')).read_bytes())['meta']
        if (sha256(raw).hexdigest()!=manifest[name] or data['signature']!=prompts.signature()
                or len(data['answers'])!=len(TASKS)*12 or data['name']!=name
                or any(data['meta'][v]!=ref[v] for v in ('model','revision','sha256'))):
            raise ValueError('bad recording')
        result[name] = data['answers']
    return result


def context(i):
    pairs = [('14','7'),('5','13')] if i<8 else [('willow','oak'),('bee','flower')]
    return [(x,judge.answer(i,x)) for x in pairs]


def validate():
    for i,(_,a,b) in enumerate(prompts.LESSONS):
        demos = [('3','4'),('6','2')] if i<8 else [('red','bird'),('table','top')]
        if [judge.answer(i,x) for x in demos]!=[a,b]:
            raise ValueError('wrong demonstration')
        all_x = demos+prompts.pool(i)+[x for x,_ in context(i)]+judge.checks(i)+judge.exam(i)
        if len(set(all_x))!=len(all_x):
            raise ValueError('overlap')


def restore(archive):
    raw = archive.dump()
    return e.Archive.load(raw,sha256(raw).hexdigest())


def course(data,order=ORDER,*,policy='active',split=True,seed=0,shift=False,
           budget=96,fault=None):
    archive = e.Archive()
    diary = []
    banks = []
    probes = feedback = paid = passive = 0
    rng = Random(11100+seed)
    for stage,name in enumerate(order):
        keys = list(TASKS)
        Random(121105+stage).shuffle(keys)
        for i in keys:
            pool = prompts.pool(i)
            queried = set()
            def ask(x):
                if x in queried or x not in pool:
                    raise ValueError('not a new classroom question')
                queried.add(x)
                j = (pool.index(x)+(5 if shift else 0))%len(pool)
                if name=='truth':
                    return judge.answer(i,pool[j])
                return data[name][i*12+j]
            price = PRICE.get(name,1)
            cap = min(4,(budget-paid)//price)
            before = archive.bank()
            trial,rows,reason = e.explore(before,pool,ask,additional=cap,split=split,
                                         policy=policy,rng=rng)
            passive += 2*price
            probes += len(queried)-2
            paid += price*(len(queried)-2)
            event = dict(source=name,task=i,status=reason,calls=len(queried))
            if trial is not None and feedback<=30:
                checks = judge.checks(i)[2*stage:2*stage+2]
                # Only this evaluator handles the opaque lesson's grading function.
                ticket,out = archive.begin(name,trial,rows,checks)
                archive = restore(archive)
                bits = [y==judge.answer(i,x) for y,x in zip(out,checks,strict=True)]
                if fault=='missing':
                    bits[0] = None
                if fault=='wrong' and feedback%6==0:
                    bits[0] = not bits[0]
                accepted = archive.settle(ticket,bits)
                feedback += 2
                event.update(status='learned' if accepted else 'held',verdict=bits)
            elif trial is not None:
                event['status'] = 'unfunded'
            if before!=archive.bank()[:len(before)] or len(queried)!=len(rows):
                raise ValueError('damaged prior or unaccounted contact')
            diary.append(event)
        archive = restore(archive)
        banks.append(archive.bank())
    return dict(banks=banks,events=diary,archive=archive,paid=paid,probes=probes,
                passive=passive,bits=feedback)


def local_guesses():
    # A local control with binary tests only. No lesson or route answers.
    # Enumerate novel simple monomials, single fragments and comparisons.
    bank = e.seed()
    used = 0
    for i in TASKS:
        numeric = i<8
        if numeric:
            options = [['number','sum',[int(j==k) for j in range(6)]] for k in range(1,6)]
            options += [['number','value',m] for m in (0,1)]
        else:
            options = [['word','splice',m] for m in e.splice12.basis()]
            options += [['word','length',m] for m in (0,1)]
        remaining = [m for m in options if m not in bank]
        if not remaining:
            continue
        model = remaining[0]
        if used+2>32:
            break
        votes = [e.infer(model,x)==judge.answer(i,x) for x in judge.checks(i)[:2]]
        used += len(votes)
        if all(votes):
            bank.append(model)
    return bank,used


def fresh(banks):
    # No teacher recordings, history, task numbers, scoring helper or fitted route IDs.
    code = """import json,sys
sys.path.insert(0,'.')
from vibeweights.explore12 import infer
rows=json.load(sys.stdin)
print(json.dumps([[infer(model,x) for x in inputs] for model,inputs in rows]))
if any(k in sys.modules for k in ('judge','prompts','study','torch','numpy')):
    raise ValueError('unexpected helper')"""
    unique = {e.digest(m):m for bank in banks for m in bank}
    items = [(m,judge.exam(0 if m[0]=='number' else 8)) for m in unique.values()]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)/'vibeweights'
        path.mkdir()
        (path/'__init__.py').write_text('')
        for module in (e,e.splice12):
            shutil.copyfile(module.__file__,path/Path(module.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
                           cwd=work,input=e.encode(items),capture_output=True,check=True,timeout=60)
    return dict(zip(unique,json.loads(p.stdout),strict=True))


def score(bank,answers,raw=None):
    results = []
    covered = []
    for i in TASKS:
        cues = context(i) if raw is None else list(zip(prompts.pool(i)[:2],raw[i*12:i*12+2],strict=True))
        model = e.select(bank,cues)
        expected = [judge.answer(i,x) for x in judge.exam(i)]
        available = any(answers[e.digest(m)]==expected for m in bank if m[0]==e.kind(cues[0][0]))
        if available:
            covered.append(i)
        right = None if model is None else sum(a==b for a,b in
                  zip(answers[e.digest(model)],expected,strict=True))
        results.append(right)
    right = sum(v or 0 for v in results)
    blank = 36*results.count(None)
    return dict(new=sum(results[i]==36 for i in TASKS if i not in OLD),
                old=sum(results[i]==36 for i in OLD),right=right,wrong=504-blank-right,
                blank=blank,found=covered,per_task=results,heads=len(bank))


def run():
    validate()
    data = read()
    trials = dict(main=course(data),base=course(data,split=False),
                  first=course(data,policy='first'),fixed=course(data,policy='fixed'),
                  shifted=course(data,shift=True),absent=course(data,fault='missing'),
                  noisy=course(data,fault='wrong'),correct=course(data,('truth',)))
    trials.update({k:course(data,(k,)) for k in data})
    trials.update({'/'.join(order):course(data,order) for order in itertools.permutations(ORDER)})
    trials.update({'random'+str(k):course(data,policy='random',seed=k) for k in range(24)})
    main = trials['main']
    local,n = local_guesses()
    direct = list(e.seed())
    for i in TASKS:
        options = e.rank(context(i))
        if options and options[0][1] not in direct:
            direct.append(options[0][1])
    extras = dict(local=local,prior=e.seed(),direct=direct)
    for name in {r['source'] for r in main['archive'].records}:
        extras['omit-'+name] = main['archive'].bank([name])
        trials['retrain-'+name] = course(data,tuple(k for k in ORDER if k!=name))
    answers = fresh([bank for run in trials.values() for bank in run['banks']]+list(extras.values()))
    report = {name:score(bank,answers) for name,bank in extras.items()}
    report['local']['bits'] = n
    for name,run in trials.items():
        result = score(run['banks'][-1],answers)
        result.update({k:run[k] for k in ('passive','paid','probes','bits')})
        report[name] = result
    for k,row in sorted(report.items()):
        if '/' not in k and not k.startswith('random'):
            print(k,*[row.get(x,0) for x in ('new','old','right','wrong','blank','paid','bits')],row['found'])
    for group in ('random','order'):
        print(group,Counter(v['new'] for k,v in report.items()
                 if k.startswith('random') and group=='random' or '/' in k and group=='order'))
    stages = []
    for name,bank in zip(ORDER,main['banks'],strict=True):
        events = [v for v in main['events'] if v['source']==name]
        stages.append(dict(source=name,status=dict(Counter(v['status'] for v in events)),
                           clean=score(bank,answers),raw=score(bank,answers,data[name])))
        print(stages[-1])
    direct_host = {name:[sum(y==judge.answer(i,x) for x,y in
                   zip(prompts.pool(i),r[i*12:i*12+12],strict=True)) for i in TASKS] for name,r in data.items()}
    print('teachers',direct_host)
    return dict(report=report,stages=stages,teachers=direct_host,events=main['events']),main['banks'][-1]


if __name__=='__main__':
    report,bank = run()
    for path,obj in [(ROOT/'results.json',report),(ROOT/'student.json',bank)]:
        raw = e.encode(obj)+b'\n'
        if sys.argv[1:]==['--record']:
            path.write_bytes(raw)
        elif path.read_bytes()!=raw:
            raise ValueError('result mismatch '+str(path))
