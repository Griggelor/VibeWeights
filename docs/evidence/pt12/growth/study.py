"""Measure selection, growth and source withdrawal. No teacher needed at replay."""
from collections import Counter
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import examiner as exam
from questions import split, signature
from vibeweights import growth12 as g, head12 as h

ROOT = Path(__file__).resolve().parent
SOURCES = ('qwen','phi','granite','gemma')
TASKS = exam.TASKS
TEACH, CHECK, TEST = split()


def read(name):
    raw = (ROOT/(name+'.json')).read_bytes()
    checksums = json.loads((ROOT/'captures.json').read_bytes())
    if g.sha256(raw).hexdigest()!=checksums[name]:
        raise ValueError('capture mismatch')
    obj = json.loads(raw)
    if (obj['name']!=name or obj['questions']!=signature() or len(obj['deltas'])!=192
            or ((obj['projections'] is None)!=(name=='gemma'))
            or (name!='gemma' and len(obj['projections'])!=192)):
        raise ValueError('wrong recording')
    return obj


def evaluate_later(models, questions=TEST):
    # The evaluator gets only anonymous executable cells and unlabeled bit strings.
    runner = """import json,sys
sys.path.insert(0,'.')
from vibeweights.growth12 import infer
cells,qs=json.load(sys.stdin)
out=[[infer(c,x) for x in qs] for c in cells]
if any(k in sys.modules for k in ('torch','numpy','examiner','questions','transformers')):
    raise ValueError('unexpected helper')
print(json.dumps(out))"""
    with tempfile.TemporaryDirectory() as work:
        dest = Path(work)/'vibeweights'
        dest.mkdir()
        (dest/'__init__.py').write_text('')
        for mod in (g,h):
            shutil.copyfile(mod.__file__,dest/Path(mod.__file__).name)
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',runner],cwd=work,
                input=g.encode([list(models.values()),questions]),capture_output=True,check=True,timeout=60)
    return dict(zip(models,json.loads(p.stdout),strict=True))


def summary(pred):
    rows = exam.score(pred,TEST)
    return {k:sum(r[k] for r in rows.values()) for k in ('right','wrong','blank')}


def record(hosts):
    if len(set(TEACH+CHECK+TEST))!=64 or list(map(len,(TEACH,CHECK,TEST)))!=[24,8,32]:
        raise ValueError('bad split')
    panels = {t:{x:exam.label(t,x) for x in CHECK} for t in TASKS}
    table = {}
    raw = {}
    # Generate every offer without access to any control marks. The host streams
    # are reused across comparisons. Prefix-only arms pay for each row once.
    pending = {}
    for host,sample in hosts.items():
        raw[host] = {}
        for j,t in enumerate(TASKS):
            values = sample['deltas'][24*j:24*(j+1)]
            features = sample['projections']
            raw[host][t] = sum((v>0)==exam.label(t,x) for x,v in zip(TEACH,values,strict=True))
            for arm,n in [('full',8),('full',16),('full',24),('shift',24),('latent',24)]:
                if features is None and arm=='latent':
                    continue
                qs = values[5:]+values[:5] if arm=='shift' else values[:n]
                latent = features[24*j:24*(j+1)] if arm=='latent' else None
                proposal = g.ticket(host,t,TEACH[:n],qs,CHECK,latent)
                pending[host,t,arm,n] = g.encode(proposal),g.digest(proposal)
    for (host,t,arm,n),(data,receipt) in pending.items():
        table[host,t,arm,n] = g.review(json.loads(data),receipt,panels[t])

    scenarios = {}
    def save(name,active,contacts,searches):
        scenarios[name] = dict(active=active,contacts=contacts,searches=searches)
    def fixed(order,arm='full',method=None,policy='strict'):
        groups = [table[host,t,arm,24] for host in order for t in TASKS]
        return g.select(groups,policy,method)
    def add(name,order,arm='full',method=None,policy='strict'):
        save(name,fixed(order,arm,method,policy),len(order)*192,len(order)*8)
    def anytime(order):
        visited,groups,queries,steps = {},[],0,0
        for host in order:
            for t in TASKS:
                if visited.get(t)==len(CHECK):
                    continue
                for n in (8,16,24):
                    offers = table[host,t,'full',n]
                    steps += 1
                    if offers[0]['hits']>=7:
                        break
                queries += n
                groups.append(offers)
                visited[t] = max(visited.get(t,0),offers[0]['hits'])
        return g.select(groups,'strict'),queries,steps

    order = tuple(hosts)
    # First measure policy comparisons, then cumulative transitions.
    for host in order:
        add('single/'+host,[host])
        add('unfiltered/'+host,[host],policy='select')
    for method in ('linear','hidden','rule','contrast'):
        add('fixed/'+method,order,method=method)
        add('complete/'+method,order,method=method,policy='select')
    for policy in ('first','last','select','strict'):
        add(policy,order,policy=policy)
    add('shifted',order,arm='shift')
    common = [k for k in order if hosts[k]['projections'] is not None]
    add('contrast_common',common,method='contrast')
    add('latent_common',common,arm='latent',method='latent')
    save('anytime',*anytime(order))
    for method in ('linear','hidden','rule','majority'):
        active = {}
        for t,marks in panels.items():
            if method=='majority':
                cell = dict(kind='linear',weights=[0]*6,bias=1 if sum(marks.values())>4 else -1)
            elif method=='rule':
                cell = g.sparse(CHECK,[2*v-1 for v in marks.values()],False)
            else:
                cell = h.fit(list(marks.items()),method)
            active[t] = dict(task=t,cell=cell,source='controls',method=method)
        save('local/'+method,active,0,len(TASKS))
    for i in range(1,len(order)+1):
        add('stage/'+str(i),order[:i])
    for perm in itertools.permutations(order):
        add('order/'+'-'.join(perm),perm)
    for removed in order:
        retained = [s for s in order if s!=removed]
        add('remove/'+removed,retained)
        # Rebuild with the deleted recording absent. The independent single-host
        # fits do not use any other host, and controls and questions stay fixed.
        groups = []
        for source in retained:
            for j,t in enumerate(TASKS):
                delta = hosts[source]['deltas'][24*j:24*(j+1)]
                proposal = g.ticket(source,t,TEACH,delta,CHECK)
                groups.append(g.review(proposal,g.digest(proposal),panels[t]))
        if g.select(groups,'strict')!=scenarios['remove/'+removed]['active']:
            raise ValueError('rebuild mismatch')
    if fixed(order)!=scenarios['strict']['active']:
        raise ValueError('restoration mismatch')

    candidates = {}
    for state in scenarios.values():
        for cell in g.detach(state['active']).values():
            candidates[g.digest(cell)] = cell
    cold = evaluate_later(candidates)
    results,answers = {},{}
    for name,state in scenarios.items():
        active = state['active']
        models = g.detach(active)
        out = {t:cold[g.digest(models[t])] if t in models else [None]*len(TEST) for t in TASKS}
        answers[name] = out
        results[name] = dict(**summary(out),contacts=state['contacts'],searches=state['searches'],
            count=len(models),nonzero=sum(map(g.size,models.values())),bytes=len(g.encode(models)),
            route={t:[v['source'],v['method'],v.get('hits')] for t,v in active.items()})
    transitions = {}
    for i,source in enumerate(order,1):
        name = 'stage/'+str(i)
        before = answers.get('stage/'+str(i-1),{t:[None]*len(TEST) for t in TASKS})
        after = answers[name]
        diff = Counter()
        for t in TASKS:
            for x,a,b in zip(TEST,before[t],after[t],strict=True):
                if a!=b:
                    y = exam.label(t,x)
                    diff['new_right' if a is None and b==y else 'new_wrong' if a is None
                         else 'lost' if a==y else 'fixed'] += 1
        transitions[source] = dict(changes=dict(diff),scores=exam.score(after,TEST))
    for name,row in results.items():
        if not name.startswith('order/'):
            print(name, *(row[k] for k in ('right','wrong','blank','contacts','searches','nonzero')))
    print('steps',[(s,v['changes']) for s,v in transitions.items()])
    print('routes',results['strict']['route'])
    print('order',Counter((s['right'],s['wrong']) for n,s in results.items() if n.startswith('order/')))
    offers = [table[source,t,'full',24] for source in order for t in TASKS]
    return dict(raw=raw,results=results,transitions=transitions),offers,g.detach(scenarios['strict']['active'])


if __name__=='__main__':
    report,ledger,model = record({s:read(s) for s in SOURCES})
    for name,obj in [('results',report),('ledger',ledger),('student',model)]:
        path = ROOT/(name+'.json')
        data = g.encode(obj)+b'\n'
        if sys.argv[1:]==['--record']:
            path.write_bytes(data)
        elif path.read_bytes()!=data:
            raise ValueError('replay changed: '+name)
