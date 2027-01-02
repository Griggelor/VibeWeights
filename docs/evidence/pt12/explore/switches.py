"""N16. Same second contact, different student. Descriptive paired replay."""
from itertools import permutations
from pathlib import Path
from random import Random
import sys
import judge
import prompts
import study as s
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent


def explore(bank,pool,ask,policy):
    if policy=='full':
        return e.explore(bank,pool,ask,additional=4)
    if policy in ('cap2','cap3'):
        return e.explore(bank,pool,ask,additional=int(policy[-1]))
    if policy!='familiar':
        raise ValueError('bad policy')
    # Reuse the same revealed prefix. No fresh call for earlier questions.
    seen = {}
    def cached(x):
        if x not in seen:
            seen[x] = ask(x)
        return seen[x]
    for cap in range(5):
        cell,rows,status = e.explore(bank,pool,cached,additional=cap)
        if len(rows)!=len(seen):
            raise ValueError('unstable prefix')
        if len(rows)<cap+2 or status=='known' or cap==4:
            return cell,rows,status
        if cap:
            matches = [m for m in bank if m[0]==e.kind(pool[0])
                       and 2*sum(e.infer(m,x)==y for x,y in rows)>len(rows)]
            if len(matches)==1:
                return None,rows,'known'


def contact(data, name, half, history,policy='full',rejected=None):
    # Disjoint inputs and verification cases. The half fixes the order for
    # every source and student, independent of teachers and grading.
    history = s.restore(history)
    tasks = list(s.TASKS)
    Random(1610+half).shuffle(tasks)
    events = []
    for i in tasks:
        full = prompts.pool(i)
        pool = full[6*half:6*half+6]
        seen = set()
        def ask(x):
            if x not in pool or x in seen:
                raise ValueError('bad contact')
            seen.add(x)
            return data[name][i*12+full.index(x)]
        before = history.bank()
        cell,rows,status = explore(before,pool,ask,policy)
        if len(seen)!=len(rows):
            raise ValueError('unaccounted usage')
        if cell is not None:
            tests = judge.checks(i)[2*half:2*half+2]
            ticket,out = history.begin(name,cell,rows,tests)
            history = s.restore(history)
            passed = [judge.answer(i,x)==y for x,y in zip(tests,out,strict=True)]
            status = 'learned' if history.settle(ticket,passed) else 'held'
            if rejected is not None and status=='held':
                rejected.append((i,rows,cell))
        if history.bank()[:len(before)]!=before:
            raise ValueError('old model changed')
        events.append((i,status,len(seen)))
    return history,events


def run(policy="full"):
    data = s.read()
    paths = {(h,b):contact(data,h,b,e.Archive()) for h in s.ORDER for b in (0,1)}
    pairs = {(a,b,k):contact(data,b,1-k,paths[a,k][0],policy)
             for a,b in permutations(s.ORDER,2) for k in (0,1)}
    outputs = s.fresh([h.bank() for h,_ in [*paths.values(),*pairs.values()]])
    teacher = {h:sum(data[h][12*i+j]==judge.answer(i,x)
                   for i in s.TASKS for j,x in enumerate(prompts.pool(i))) for h in data}
    print(policy,'teacher',teacher)
    def score(path):
        history,events = path
        return s.score(history.bank(),outputs),sum(n for _,_,n in events)
    results = {}
    for (a,b,k),path in pairs.items():
        prior,_ = score(paths[a,k])
        cold,cost = score(paths[b,1-k])
        final,calls = score(path)
        old = set(prior['found'])
        gain = sorted(set(final['found'])-old)
        if calls>84 or sum(status in ('learned','held') for _,status,_ in path[1])>14:
            raise ValueError('budget exceeded')
        if not old.issubset(final['found']):
            raise ValueError('lost parameters')
        events = path[1]
        skipped = {i for i,status,_ in events if status=='known'}
        row = dict(first=sorted(old-set(s.OLD)),alone=sorted(set(cold['found'])-set(s.OLD)),
                   gain=gain,wrong_skip=sorted(skipped-old),known=len(skipped & old),
                   missed=sorted(set(cold['found'])-set(final['found'])),
                   spent_known=sum(n-2 for i,_,n in events if i in old),
                   learned=[i for i,status,_ in events if status=='learned'],
                   checks=2*sum(status in ('learned','held') for _,status,_ in events),
                   calls=calls,full_cold_calls=cost,wrong=final['wrong'],
                   route_delta=final['right']-prior['right'])
        results[f'{a}/{b}/{k}'] = row
    print({key:sum(len(r[key]) if isinstance(r[key],list) else r[key] for r in results.values())
           for key in next(iter(results.values()))})
    print('gemma to qwen',results['gemma/qwen/0']['gain'])
    return dict(teacher=teacher,pairs=results)


if __name__=='__main__':
    raw = e.encode({key:run(key) for key in ('full','cap2','cap3','familiar')})+b'\n'
    path = ROOT/'switches.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
