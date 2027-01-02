"""N6. Decide from classroom evidence, then grade frozen anonymous models."""
from collections import Counter
import itertools
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import exam
import lessons
from vibeweights import forage12 as f

ROOT = Path(__file__).resolve().parent
HOSTS = ('qwen','phi','granite','gemma')
TASKS = tuple(lessons.BANK)
POOLS = {t:lessons.BANK[t][-1].split() for t in TASKS}
PRIMARY = (0,4,8,12)


def source():
    hashes = json.loads((ROOT/'captures.json').read_bytes())
    all_rows = {}
    for k in HOSTS:
        raw = (ROOT/(k+'.json')).read_bytes()
        data = json.loads(raw)
        ref = json.loads((ROOT.parent/'growth'/(k+'.json')).read_bytes())['meta']
        if (sha256(raw).hexdigest()!=hashes[k] or data['signature']!=lessons.signature()
                or data['name']!=k or any(data['meta'][v]!=ref[v] for v in ('model','revision','sha256'))):
            raise ValueError('bad recording')
        all_rows[k] = {(t,x):y for (t,x,_),y in zip(lessons.prompts(),data['words'],strict=True)}
    return all_rows


def train(hosts,order,sizes,policy,shift=False):
    own = {t:exam.SEED[t][:n] for t,n in zip(TASKS,sizes,strict=True)}
    student = f.Pupil(own,{t:exam.AUDIT[t][:4] for t in TASKS},POOLS)
    stages = [student.heads]
    events = []
    calls = set()
    for i,name in enumerate(order):
        def ask(t,x):
            item = (name,t,x)
            if item in calls or x not in POOLS[t]:
                raise ValueError('repeated or unauthorized contact')
            calls.add(item)
            key = POOLS[t][(POOLS[t].index(x)+5)%24] if shift else x
            return hosts[name][t,key]
        ticket = student.begin(name,ask,policy=policy)
        offers = {t:o['trial'] for t,o in student.pending['offers'].items()}
        feedback = {t:exam.AUDIT[t][4+i*2:6+i*2] for t in TASKS}
        log = student.settle(ticket,feedback)
        events.append((name,log,offers))
        stages.append(student.heads)
    if calls!=student.used or len(calls)>64:
        raise ValueError('invalid budget')
    enriched = {t:f.add(student.heads[t],student.checks[t]) for t in TASKS}
    return stages,events,enriched,len(calls)


def isolated(models):
    # The fresh process has no teacher, previous answers, key, learner state or numpy.
    runner = """import json,sys
sys.path.insert(0,'.')
from forage12 import predict
models,inputs = json.load(sys.stdin)
assert not any(k in sys.modules for k in ('exam','lessons','torch','numpy'))
print(json.dumps({key:[predict(m,x) for x in inputs[t]] for key,(t,m) in models.items()}))"""
    with tempfile.TemporaryDirectory() as work:
        shutil.copyfile(f.__file__,Path(work)/'forage12.py')
        inputs = {t:[x for x,_ in exam.TEST[t]] for t in TASKS}
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',runner],
                           cwd=work,input=f.encode([models,inputs]),capture_output=True,check=True,timeout=60)
    return json.loads(p.stdout)


def measure(hosts):
    runs = {}
    for sizes in [PRIMARY[i:]+PRIMARY[:i] for i in range(4)]+[(0,)*4,(12,)*4]:
        label = '-'.join(map(str,sizes))
        variants = dict(paired=(HOSTS,'paired',False),shift=(HOSTS,'paired',True))
        variants.update({k:(HOSTS,k,False) for k in ('blind','rotate','keep','rate')})
        variants.update({k:((k,)*4,'paired',False) for k in HOSTS})
        if sizes==PRIMARY:
            variants.update({'/'.join(order):(order,'paired',False)
                             for order in itertools.permutations(HOSTS)})
        runs[label] = {k:train(hosts,order,sizes,policy,shift) for k,(order,policy,shift) in variants.items()}
    models = {}
    def key(t,m):
        return sha256(f.encode((t,m))).hexdigest()
    for choices in runs.values():
        for stages,events,extra,_ in choices.values():
            for panel in [*stages,extra,*(v[2] for v in events)]:
                models.update({key(t,m):(t,m) for t,m in panel.items()})
    cold = isolated(models)
    def hits(t,m):
        return {i for i,(p,(_,y)) in enumerate(zip(cold[key(t,m)],exam.TEST[t],strict=True)) if p==y}
    def score(heads,ref):
        out = {}
        for t,m in heads.items():
            a,b = hits(t,ref[t]),hits(t,m)
            out[t] = [len(b),len(b-a),len(a-b)]
        return dict(total=[sum(v) for v in zip(*out.values(),strict=True)],tasks=out)
    result = {}
    details = []
    for label,choices in runs.items():
        table = {}
        for name,(stages,events,extra,cost) in choices.items():
            table[name] = dict(end=score(stages[-1],stages[0])['total'],
                               local=score(extra,choices['keep'][2])['total'],cost=cost)
            if label=='0-4-8-12' and name=='paired':
                for i,(k,log,offers) in enumerate(events):
                    for t,m in offers.items():
                        log[t]['unseen'] = score({t:m},stages[i])['total']
                    details.append(dict(source=k,offers=log,after=score(stages[i+1],stages[0])))
        result[label] = table
        print(label,'final/gains/losses, adding local corrections, requests')
        for k,r in table.items():
            if '/' not in k:
                print(k,*r.values())
        if label=='0-4-8-12':
            print('order',Counter(r['end'][0] for k,r in table.items() if '/' in k))
    direct = {k:{t:sum(answers[t,x]==y for x,y in exam.TEACH[t]) for t in TASKS}
              for k,answers in hosts.items()}
    print('direct',direct)
    for row in details:
        print(row['source'],row['after']['total'],[(k,v['retain'],v['unseen']) for k,v in row['offers'].items()])
    return dict(results=result,details=details,teacher=direct),runs['0-4-8-12']['paired'][0][-1]


if __name__=='__main__':
    report,student = measure(source())
    for name,obj in [('results',report),('student',student)]:
        path = ROOT/(name+'.json')
        raw = f.encode(obj)+b'\n'
        if sys.argv[1:]==['--record']:
            path.write_bytes(raw)
        elif path.read_bytes()!=raw:
            raise ValueError('changed '+name)
