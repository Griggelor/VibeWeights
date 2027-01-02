"""Frozen N63 comparisons. The learner receives neither exam inputs nor evaluator."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'validation'),str(HERE.parents[3]/'src')]
import confirm62 as old
from confirm62 import g,z,s
from vibeweights.inquiry12 import Inquiry
import fresh63
import judge63

PARAMS = json.loads((old.ROOT/'selector.json').read_bytes())['new']['long']


def tasks():
    hashes = json.loads((HERE/'captures.json').read_bytes())
    columns = []
    for name in s.HOSTS:
        raw = (HERE/(name+'.json')).read_bytes().replace(b'\r\n',b'\n')
        host = json.loads(raw)
        if (g.sha256(raw).hexdigest()!=hashes[name] or host['name']!=name
                or host['questions']!=fresh63.signature() or len(host['deltas'])!=192
                or host['meta']['sha256']!=s.old.s.read(name)['meta']['sha256']):
            raise ValueError('incompatible capture')
        columns.append(host['deltas'])
    a,b,c = fresh63.split()
    if [len(a),len(b),len(c)]!=[24,8,32] or len(set(a+b+c))!=64:
        raise ValueError('bad split')
    for i in range(8):
        yield a,b,[v[24*i:24*i+24] for v in columns],lambda x,i=i:judge63.truth(i,x),c


def replay(a,b,lines,lesson):
    model = z.Growth(a,b,lines,PARAMS)
    model._events = [(model.keys.index(x),y,1) for x,y in lesson.items()]
    return model.contest().head


def measure(data):
    rows,bank,cells = [],[],{}
    for a,b,lines,judge,exam in data:
        row = dict(methods={},lessons={},checks={})
        rows.append(row)

        def ask(x):
            if x not in a+b or x in lesson or len(lesson)>=24:
                raise ValueError('invalid billing')
            lesson[x] = judge(x)
            return lesson[x]

        def record(name,head,plan):
            if len(lesson)!=24 or row['lessons'].setdefault(plan,list(lesson))!=list(lesson):
                raise ValueError('lesson mismatch')
            tag = g.digest(head)
            cells[tag] = head
            row['methods'][name] = dict(id=tag,plan=plan,
                errors=sum(g.infer(head,x)!=y for x,y in lesson.items()),
                positives=sum(lesson.values()))

        for mode,sources in [('local',[]),('pooled',lines),
                             *((k,[v]) for k,v in zip(s.HOSTS,lines,strict=True))]:
            lesson = {}
            head,asked = old.control(a,b,sources,PARAMS,ask)
            if list(lesson)!=asked:
                raise ValueError('unaccounted control')
            record(mode,head,mode)
            if mode=='local':
                record('local+four',replay(a,b,lines,lesson),mode)
        lesson = {}
        leader,_,_ = old.q.run(a,b,lines,PARAMS,ask,'leader')
        record('leader',leader,'leader')
        for seed in (63,64,65):
            lesson = {}
            model = Inquiry(a,b,lines,PARAMS,seed=seed)
            trace = []
            while (proposal:=model.preview()) is not None:
                ticket,x = model.issue()
                if x!=proposal[0]:
                    raise ValueError('preview changed')
                trace.append(proposal[1])
                model.reply(ticket,ask(x))
            result = model.result()
            tag = str(seed)
            chosen = int(result.losses[1]<result.losses[0])
            row['checks'][tag] = dict(losses=result.losses,chosen=chosen,gains=trace)
            record(tag,result.head,tag)
            record(tag+'-self',result.local,tag)
            record(tag+'-four',result.challenger,tag)
            if seed==63:
                bank.append([result.local,result.challenger,chosen])
        print('trained',len(rows),flush=True)

    exam = data[0][-1]
    if any(t[-1]!=exam for t in data):
        raise ValueError('incompatible exam')
    cold = s.old.s.evaluate_later(cells,exam)
    for row,(_,_,_,judge,_) in zip(rows,data,strict=True):
        truth = list(map(judge,exam))
        row['positives'] = sum(truth)
        for obj in row['methods'].values():
            pairs = list(zip(cold[obj['id']],truth,strict=True))
            obj.update(right=sum(x==y for x,y in pairs),fp=pairs.count((1,0)),fn=pairs.count((0,1)))
    summary = {}
    for mode in rows[0]['methods']:
        items = [r['methods'][mode] for r in rows]
        totals = {k:sum(m[k] for m in items) for k in ('right','fp','fn')}
        totals['tasks'] = [m['right'] for m in items]
        totals['perfect_but_wrong'] = sum(m['errors']==0 and m['right']<32 for m in items)
        summary[mode] = totals
        print(mode,totals,flush=True)
    return dict(rows=rows,bank=bank,summary=summary)


if __name__=='__main__':
    if sys.argv[1:]==['fruit']:
        s.old.save(HERE/'fruit.json',measure(list(old.tasks())))
    elif not sys.argv[1:]:
        s.old.save(HERE/'result.json',measure(list(tasks())))
    else:
        raise ValueError('unknown study')
