"""Frozen student comparison. The panel and labels stay outside the learner."""
from collections import Counter
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'growth'))
import active
import challenge_test
import specialize
import stream
import study as s
import opponent
from vibeweights import choice12 as c, growth12 as g

HOSTS = s.SOURCES
MODES = ('all','local','select','sample','fixed','shop0','shop1','shop3','shop4',
         'replace','last','pooled','shift','missing','flip','stop','none',
         'prior','joint','sequence','branch','opponent','always',*HOSTS)


def panel(name):
    if name=='switch':
        return s.split(),{k:s.read(k) for k in HOSTS},lambda i,x:s.exam.label(s.TASKS[i],x)
    if name=='tree':
        return challenge_test.challenge.split(),challenge_test.read_hosts(),challenge_test.truth
    if name=='fresh':
        import fresh
        import fresh_judge
        folder = ROOT
    elif name=='confirm':
        import confirm as fresh
        import confirm_judge as fresh_judge
        folder = ROOT/'confirmation'
    else:
        raise ValueError('unknown panel')
    expected = json.loads((folder/'captures.json').read_bytes())
    hosts = {}
    for k in HOSTS:
        raw = (folder/(k+'.json')).read_bytes().replace(b'\r\n',b'\n')
        record = json.loads(raw)
        if (g.sha256(raw).hexdigest()!=expected[k] or record['name']!=k
                or record['questions']!=fresh.signature() or len(record['deltas'])!=192
                or record['meta']['sha256']!=s.read(k)['meta']['sha256']):
            raise ValueError('unverified capture')
        hosts[k] = record
    return fresh.split(),hosts,fresh_judge.truth


def learn(tr,extra,lines,judge,mode,order):
    """No examiner rows in scope. Meter both forms of information separately."""
    asked = {}
    reads = set()
    def read(k,x):
        if (k,x) in reads or x not in tr:
            raise ValueError('bad host request')
        reads.add((k,x))
        return lines[k][(tr.index(x)+(5 if mode=='shift' else 0))%len(tr)]
    def ask(x):
        if x in asked or x not in tr+extra or len(asked)>=8 or mode=='none':
            raise ValueError('invalid review')
        answer = judge(x)
        if len(asked)==5:
            if mode=='missing':
                answer = None
            if mode=='flip':
                answer = 1-answer
        asked[x] = answer
        return answer
    events = []
    owner = None
    if mode in ('prior','joint','sequence','branch','opponent','always',*HOSTS):
        names = [] if mode in ('prior','branch') else [mode] if mode in HOSTS else order
        values = [[read(k,x) for x in tr] for k in names]
        if mode=='sequence':
            steps = list(stream.replay(tr,extra,zip(names,values,strict=True),ask))
            head = steps[-1]['child']
        elif mode=='branch':
            head = specialize.continue_learning(tr+extra,{},ask,'always',8)['child']
        elif mode=='opponent':
            head = opponent.learn(tr,extra,values,ask)
        elif mode=='always':
            head = g.sparse(tr,values[-1],True)
        else:
            head = active.learn(tr,extra,values,ask)['head']
    else:
        student = c.Student(tr,extra)
        events.append(student.visit('self',None,ask,budget=0 if mode=='none' else 4))
        aliases = {f'h{j}':name for j,name in enumerate(order)}
        if mode.startswith('shop'):
            student,path = c.shop(student,aliases,lambda k,x:read(aliases[k],x),ask,
                                  refinements=int(mode[-1]))
            events += path
        elif mode!='stop':
            policy = 'all' if mode in ('shift','missing','flip','none') else mode
            for alias,k in aliases.items():
                student = c.Student.load(student.dump(),tr,extra)
                events.append(student.visit(alias,lambda x:read(k,x),ask,policy=policy,
                                            budget=0 if mode=='none' else 1))
        student = c.Student.load(student.dump(),tr,extra)
        if len(reads)!=sum(ev['reads'] for ev in events) or len(asked)!=sum(
                len(ev['questions']) for ev in events):
            raise ValueError('unreported cost')
        head = student.head
        owner = aliases.get(student.origin,student.origin)
        if any(g.infer(head,x)!=y for x,y in asked.items() if y is not None):
            raise ValueError('earlier evidence lost')
        for ev in events:
            for field in ('source','origin'):
                ev[field] = aliases.get(ev[field],ev[field])
    return dict(head=head,owner=owner,events=events,reads=len(reads),bits=len(asked),
                usable=sum(v is not None for v in asked.values()))


def measure(name):
    (tr,extra,exam),hosts,truth = panel(name)
    if (len(set(tr+extra+exam))!=64 or list(map(len,(tr,extra,exam)))!=[24,8,32]
            or len({len(v['deltas']) for v in hosts.values()})!=1):
        raise ValueError('bad split or records')
    count = len(hosts[HOSTS[0]]['deltas'])//24
    runs = {}
    cells = {}
    for i in range(count):
        lines = {k:v['deltas'][24*i:24*i+24] for k,v in hosts.items()}
        def process(method,order):
            rec = learn(tr,extra,lines,lambda x:truth(i,x),method,order)
            for event in [rec,*rec['events']]:
                cell = event.pop('head')
                cells[g.digest(cell)] = cell
                event['id'] = g.digest(cell)
            return rec
        for mode in MODES:
            runs.setdefault(mode,[]).append(process(mode,HOSTS))
        for order in itertools.permutations(HOSTS):
            runs.setdefault('/'.join(order),[]).append(process('all',order))
    # Only anonymous cells and unlabeled inputs are passed to the fresh interpreter.
    cold = s.evaluate_later(cells,exam)
    correct = [[truth(i,x) for x in exam] for i in range(count)]
    def flags(r,i):
        return [v==y for v,y in zip(cold[r['id']],correct[i],strict=True)]
    summary = {}
    for mode,records in runs.items():
        total = Counter()
        tasks = []
        for i,r in enumerate(records):
            hits = flags(r,i)
            tasks.append(sum(hits))
            total.update({key:r[key] for key in ('reads','bits','usable')})
            total['right'] += sum(hits)
            total['blank'] += cold[r['id']].count(None)
            if r['events']:
                start = prev = flags(r['events'][0],i)
                for event in r['events'][1:]:
                    after = flags(event,i)
                    gain = sum(b and not a for a,b in zip(prev,after,strict=True))
                    loss = sum(a and not b for a,b in zip(prev,after,strict=True))
                    event.update(gain=gain,loss=loss)
                    total[event['outcome']] += 1
                    total['switch_lost'] += loss
                    total['switch_gained'] += gain
                    prev = after
                total['lost'] += sum(a and not b for a,b in zip(start,hits,strict=True))
                total['gained'] += sum(b and not a for a,b in zip(start,hits,strict=True))
        summary[mode] = dict(total,tasks=tasks)
    order_scores = [row['right'] for k,row in summary.items() if '/' in k]
    print(name,[(k,summary[k]['right']) for k in MODES],flush=True)
    print('orders',min(order_scores),sum(order_scores),max(order_scores),flush=True)
    primary = runs['all']
    return dict(summary=summary,primary=primary,
                models=[cells[r['id']] for r in primary],allocation=runs['shop3'])


def save(path,data):
    raw = g.encode(data)+b'\n'
    if path.exists():
        if path.read_bytes().replace(b'\r\n',b'\n')!=raw:
            raise ValueError('replay changed')
    else:
        path.write_bytes(raw)


if __name__=='__main__':
    for name in sys.argv[1:]:
        save(ROOT/(name+'-result.json'),measure(name))
