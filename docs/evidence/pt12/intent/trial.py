"""N19. Equal observations, interleaved requests, sealed decisions, detached exam."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile

import inputs19 as inp
import panel
from vibeweights import intent12 as learner, explore12 as e

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'explore'))
import retry
import router

HOSTS = ('qwen','gemma','phi','granite')
TASKS = tuple(range(len(panel.TEXT)))
MAIN = HOSTS[:2]


def start():
    return retry.replay(('gemma','qwen',0))['next','gemma','qwen',0][0]


def read():
    result = {}
    manifest = json.loads((ROOT/'captures.json').read_bytes())
    for name in HOSTS:
        raw = (ROOT/(name+'.json')).read_bytes()
        record = json.loads(raw)
        ref = json.loads((ROOT.parent/'explore'/(name+'.json')).read_bytes())['meta']
        if (sha256(raw).hexdigest()!=manifest[name] or record['name']!=name or
                record['signature']!=inp.signature() or len(record['answers'])!=10*len(TASKS)
                or any(record['meta'][v]!=ref[v] for v in ('model','revision','sha256'))):
            raise ValueError('bad recording')
        result[name] = record['answers']
    return result


def episode(bank,data,hosts=MAIN,policy='active',fault='',seed=0,reverse=True,boundary=False):
    rng = Random(19000+seed)
    requests = list(TASKS)
    rng.shuffle(requests)
    index = {str(n):i for n,i in enumerate(requests)}
    streams = {key:[] for key in index}
    log = []
    tickets = list(index)
    for turn in range(6):
        rng.shuffle(tickets)
        for key in tickets:
            i = index[key]
            pool = inp.pool(i)
            rows = streams[key]
            if policy=='random':
                x = rng.choice([x for x in pool if x not in dict(rows)])
            elif policy in ('fixed','local'):
                x = pool[turn]
            elif policy in ('active','direct'):
                x = learner.question(bank,pool,rows)
            else:
                raise ValueError('bad policy')
            host = hosts[turn%len(hosts)]
            pos = pool.index(x)
            if x in dict(rows):
                raise ValueError('repeat')
            y = (panel.answer(i,x) if host=='clean' else
                 data[host][10*i+((pos+3)%10 if fault=='shift' else pos)])
            rows.append((x,y))
            log.append([key,host,pos])
    batch = learner.Batch(bank)
    replies = []
    for key in tickets:
        i = index[key]
        checks = inp.checks(i)
        if boundary and not panel.is_num(i):
            checks = learner.boundary_checks(bank,streams[key],checks,[('cedar','birch'),('pink','blue')])
            if set(checks)&set(panel.exam(i)):
                raise ValueError('disclosed challenge')
        props = batch.begin(key,panel.TEXT[i][0],streams[key],checks,
                            direct=policy in ('direct','local'))
        for t,x,y in props:
            bit = panel.answer(i,x)==y
            n = len(replies)+1
            if fault=='missing' and n%5==0:
                bit = None
            if fault=='flipped' and n%7==0:
                bit = not bit
            replies.append((t,bit))
    if len(replies)!=4*len(TASKS) or len(log)!=6*len(TASKS):
        raise ValueError('cost drift')
    for t,bit in (reversed(replies) if reverse else replies):
        batch.reply(t,bit)
    result = batch.finish()
    if result['bank'][:len(bank)]!=bank:
        raise ValueError('prior changed')
    return dict(result=result,index=index,contacts=log,usable=sum(bit is not None for t,bit in replies))


def fresh(payloads,queries):
    # The child has no panel, training code, source, answer key or exercise numbers.
    code = """import json,sys
sys.path.insert(0,'.')
from vibeweights import intent12 as l
from vibeweights import explore12 as e
raw,queries = json.load(sys.stdin)
out = []
for state in raw:
    student = l.load(e.encode(state))
    models = student[0]
    outputs = {k:[e.infer(m,x) for x in queries[m[0]]] for k,m in models.items()}
    routes = [[l.route(student,text,x,guard=b) for text,x in queries['texts']] for b in (True,False)]
    out.append([outputs,routes])
print(json.dumps(out))
"""
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)/'vibeweights'
        path.mkdir()
        (path/'__init__.py').write_text('')
        for module in (learner,learner.language,e,e.splice12):
            shutil.copyfile(module.__file__,path/Path(module.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
                           cwd=work,input=e.encode([payloads,queries]),capture_output=True,check=True,timeout=60)
    return json.loads(p.stdout)


def judge(run,outs,routes,targets,queries,prior):
    result = run['result']
    proper = {i:{k for k,ys in outs.items() if ys==y} for i,y in targets.items()}
    old = {i for i,ids in proper.items() if prior & ids}
    if len(old)!=13:
        raise ValueError('lost existing capability')
    details = {}
    for key,i in run['index'].items():
        row = result['decisions'][key]
        ident = row['skill']
        details[i] = dict(row,old=i in old,correct=ident in proper[i])
    d = list(details.values())
    def evaluate(ids):
        scores = [None if k is None else sum(a==b for a,b in zip(outs[k],targets[i],strict=True))
                  for i,k in zip(list(TASKS)*2,ids,strict=True)]
        return dict(perfect=scores.count(30),open=scores.count(None),
                    wrong=sum(v is not None and v!=30 for v in scores),
                    old=sum(v==30 and j%len(TASKS) in old for j,v in enumerate(scores)),
                    right_pairs=sum(v or 0 for v in scores))
    bound = {ident:[] for _,ident in result['bindings']}
    for text,ident in result['bindings']:
        bound[ident].append(text)
    state = router.build([m for m in result['bank'] if e.digest(m) in bound],bound)
    lex = [router.choose(state,text,x) for text,x in queries['texts']]
    return dict(correct=sum(r['correct'] for r in d),known=sum(r['correct'] and r['old'] for r in d),
                new=sum(r['correct'] and not r['old'] for r in d),
                wrong=sum(r['skill'] is not None and not r['correct'] for r in d),
                false_known=sum(r['status']=='known' and not r['old'] for r in d),
                open=sum(r['skill'] is None for r in d),second=sum(r['correct'] and r['choice']==1 for r in d),
                retained=len(old),available=sum(bool(ids) for ids in proper.values()),
                calls=len(run['contacts']),bits=run['usable'],rows=details,language=evaluate(routes[0]),
                forced=evaluate(routes[1]),lex=evaluate([e.digest(m) if m else None for m in lex]))


def run():
    data = read()
    bank = start()
    plans = dict(active={},fixed=dict(policy='fixed'),reverse=dict(hosts=MAIN[::-1]),
                 direct=dict(policy='direct'),local=dict(policy='local'),
                 clean=dict(policy='local',hosts=('clean',)),
                 missing=dict(fault='missing'),flipped=dict(fault='flipped'),shift=dict(fault='shift'))
    for h in HOSTS:
        plans[h] = dict(hosts=(h,))
        plans[h+'_fixed'] = dict(hosts=(h,),policy='fixed')
    plans.update({'random'+str(i):dict(policy='random',seed=i) for i in range(12)})
    runs = {k:episode(bank,data,**v) for k,v in plans.items()}
    if episode(bank,data,reverse=False)!=runs['active']:
        raise ValueError('order dependence')
    targets = {i:[panel.answer(i,x) for x in panel.exam(i)] for i in TASKS}
    queries = dict(number=panel.exam(0),word=panel.exam(8),
        texts=[[panel.TEXT[i][j],panel.exam(i)[0]] for j in (1,2) for i in TASKS])
    payloads = [json.loads(learner.export(r['result'])) for r in runs.values()]
    answers = fresh(payloads,queries)
    report = {}
    for (name,path),(outputs,routes) in zip(runs.items(),answers,strict=True):
        score = judge(path,outputs,routes,targets,queries,set(map(e.digest,bank)))
        report[name] = score
        print(name,*[score[k] for k in ('correct','known','new','wrong','false_known','open','second','available')],
              *[(score[k]['perfect'],score[k]['wrong']) for k in ('language','lex','forced')])
    return {'scores':report,'contacts':runs['active']['contacts']},payloads[0]


if __name__=='__main__':
    for name,obj in zip(('results','student'),run(),strict=True):
        path = ROOT/(name+'.json')
        raw = e.encode(obj)+b'\n'
        if sys.argv[1:]==['--record']:
            path.write_bytes(raw)
        elif path.read_bytes()!=raw:
            raise ValueError('different replay')
