"""Equal-question ablations of the evolving private head. Never feed back exam scores."""
from collections import Counter
import json
import sys

import study_paths as s
from vibeweights import sprout12 as z

g,ROOT = s.g,s.ROOT
BUDGETS = (8,12,16,24,32)


def follow():
    import followup as panel
    import followup_judge
    directory = ROOT/'later'
    hashes = json.loads((directory/'captures.json').read_bytes())
    all_rows = []
    for k in s.HOSTS:
        raw = (directory/(k+'.json')).read_bytes().replace(b'\r\n',b'\n')
        host = json.loads(raw)
        if (g.sha256(raw).hexdigest()!=hashes[k] or host['name']!=k
                or host['questions']!=panel.signature() or len(host['deltas'])!=192
                or host['meta']['sha256']!=s.old.s.read(k)['meta']['sha256']):
            raise ValueError('bad followup capture')
        all_rows.append(host['deltas'])
    a,b,c = panel.split()
    if [len(a),len(b),len(c)]!=[24,8,32] or len(set(a+b+c))!=64:
        raise ValueError('bad split')
    for i in range(8):
        yield a,b,[v[24*i:24*i+24] for v in all_rows],lambda x,i=i:followup_judge.truth(i,x),c


class Reset(z.Growth):
    def _parent(self,rows):
        return None


def trial(args,judge,params):
    obj = z.Growth(*args,params)
    reset = Reset(*args,params)
    result = {}
    seen = []
    for t in range(1,33):
        token,x = obj.issue()
        if x not in obj.keys or x in seen:
            raise ValueError('unexpected question')
        y = judge(x)
        seen.append(x)
        obj.reply(token,y)
        # Counterfactual without inheritance, on exactly the same questions.
        reset._events.append((obj.keys.index(x),y,1))
        reset._cache = None
        if t==12:
            state = obj.contest()
            obj = z.Growth.load(obj.dump(),args[0],args[1],params)
            if obj.contest()!=state:
                raise ValueError('resume changed predictions')
        if t not in BUDGETS:
            continue
        r = obj.contest()
        heads = dict(zip(z.ROUTES,r.heads,strict=True))
        heads['growth'] = r.head
        heads['reset'] = reset.contest().head
        no_credit = min(range(4),key=lambda k:(r.errors[k],k))
        heads['no_credit'] = r.heads[no_credit]
        # Fixed capacity and continuous controls all receive the same examples.
        result[t] = heads,r
    return result,seen


def measure(name):
    tasks = list(follow() if name=='later' else s.tasks(name))
    params = json.loads((ROOT/'selector.json').read_bytes())['new' if name=='later' else name]
    cells,events,queries,models = {},[],[],[]
    for tr,extra,lines,judge,exam in tasks:
        result,seen = trial((tr,extra,lines),judge,params['long'])
        local,_ = trial((tr,extra,[]),judge,params['long'])
        queries.append(seen)
        models.append(result[24][0]['growth'])
        baseline,asked = s.course(tr,extra,lines,judge,params['long'],steps=32)
        row = {}
        for t,(heads,r) in result.items():
            heads['local_growth'] = local[t][0]['growth']
            heads['parallel'] = baseline[t-1].head
            ids = {}
            for k,head in heads.items():
                tag = g.digest(head)
                ids[k] = tag
                cells[tag] = head
            row[t] = dict(ids=ids,winner=z.ROUTES[r.winner],mistakes=r.mistakes,errors=r.errors,
                          parallel_questions=min(t,len(asked)))
        events.append(row)
    cold = s.old.s.evaluate_later(cells,exam)
    result = {}
    for t in BUDGETS:
        totals = Counter()
        owners = Counter()
        hits = []
        for i,row in enumerate(events):
            answers = [tasks[i][3](x) for x in exam]
            def correct(tag):
                return [a==b for a,b in zip(cold[tag],answers,strict=True)]
            flags = {k:correct(tag) for k,tag in row[t]['ids'].items()}
            previous = correct(row[8]['ids']['growth'])
            totals.update({k:sum(v) for k,v in flags.items()})
            totals['gain'] += sum(a and not b for a,b in zip(flags['growth'],previous))
            totals['loss'] += sum(b and not a for a,b in zip(flags['growth'],previous))
            totals['parallel_questions'] += row[t]['parallel_questions']
            owners[row[t]['winner']] += 1
            hits.append(sum(flags['growth']))
        result[str(t)] = dict(totals,winners=dict(owners),tasks=hits)
        print(name,t,dict(totals),dict(owners),flush=True)
    return dict(result=result,events=[{str(k):v for k,v in row.items()} for row in events],
                queries=queries,models24=models)


if __name__=='__main__':
    for name in sys.argv[1:]:
        s.old.save(ROOT/('growth-'+name+'.json'),measure(name))
