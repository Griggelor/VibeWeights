"""N13. Keep part of the teaching budget available for later hosts."""
from collections import Counter
from functools import lru_cache
import itertools
from pathlib import Path
from random import Random
import sys

import judge
import prompts
import study as s
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1024)
def evidence(rows):
    # Pure fit cache keyed only by observations already revealed.
    return e.rank(rows)


def support(rows,archive):
    options = evidence(tuple(rows))
    if not options:
        return (0,0,0)
    count,cell = options[0]
    competition = sum(n==count for n,_ in options)
    previous = sum(r['cell']==cell and not r['accepted'] for r in archive.records)
    return (count-previous,count/len(rows),-competition)


def follow(archive,offers,*,priority,price,credits,verdicts,verify):
    """Offers are (pool, ask). No names for lessons, no new correct examples."""
    before = archive.bank()
    candidates = []
    log = []
    paid = 0
    used = 0
    for j,(pool,ask) in enumerate(offers):
        rows = [(x,ask(x)) for x in pool[:2]]
        old = e.select(before,rows)
        log.append(dict(status='known' if old else 'waiting',calls=2))
        if not old:
            candidates.append((j,rows))
    if priority:
        candidates.sort(key=lambda c:support(c[1],archive),reverse=True)
    queue = []
    for j,initial in candidates:
        pool,ask = offers[j]
        cap = min(4,(credits-paid)//price)
        cached = dict(initial)
        def request(x):
            return cached[x] if x in cached else ask(x)
        cell,rows,status = e.explore(before,pool,request,additional=cap)
        paid += price*(len(rows)-2)
        log[j].update(status=status,calls=len(rows))
        if cell is not None:
            queue.append((j,rows,cell))
    if priority:
        queue.sort(key=lambda c:support(c[1],archive),reverse=True)
    for j,rows,trial in queue:
        if trial in archive.bank():
            log[j]['status'] = 'duplicate'
        elif used+2>verdicts:
            log[j]['status'] = 'unfunded'
        else:
            accepted = verify(j,rows,trial)
            used += 2
            log[j].update(status='learned' if accepted else 'held',candidate=e.digest(trial))
    return log,paid,used


def train(data,order=s.ORDER,*,priority=True,split_budget=True):
    history = e.Archive()
    events = []
    stages = []
    credits = bits = 0
    for stage,name in enumerate(order):
        tasks = list(s.TASKS)
        Random(121105+stage).shuffle(tasks)
        seen = set()
        def bind(i):
            pool = prompts.pool(i)
            def ask(x):
                if (i,x) in seen or x not in pool:
                    raise ValueError('repeated or unauthorized contact')
                seen.add((i,x))
                return data[name][i*12+pool.index(x)]
            return pool,ask
        def verify(j,rows,trial):
            i = tasks[j]
            checks = judge.checks(i)[stage*2:stage*2+2]
            token,output = history.begin(name,trial,rows,checks)
            answer = [judge.answer(i,x)==v for x,v in zip(checks,output,strict=True)]
            return history.settle(token,answer)
        contacts = [bind(i) for i in tasks]
        horizon = (stage+1)/len(order) if split_budget else 1
        log,paid,used = follow(history,contacts,priority=priority,price=s.PRICE[name],
             credits=int(horizon*96)-credits,verdicts=int(horizon*32)-bits,verify=verify)
        if sum(r['calls'] for r in log)!=len(seen) or paid!=(len(seen)-28)*s.PRICE[name]:
            raise ValueError('cost mismatch')
        credits += paid
        bits += used
        history = s.restore(history)
        stages.append(history.bank())
        events.extend(dict(**row,task=i,source=name) for i,row in zip(tasks,log,strict=True))
    return dict(banks=stages,events=events,paid=credits,bits=bits,archive=history)


def run():
    data = s.read()
    paths = dict(prioritized=train(data),equal=train(data,priority=False),
                 priority_only=train(data,split_budget=False))
    for order in itertools.permutations(s.ORDER):
        paths['/'.join(order)] = train(data,order)
    main = paths['prioritized']
    finals = {k:v['banks'][-1] for k,v in paths.items()}
    for name in s.ORDER:
        retained = main['archive'].bank([name]) if any(
                    r['source']==name for r in main['archive'].records) else main['archive'].bank()
        finals['withdraw/'+name] = retained
        finals['rebuild/'+name] = train(data,tuple(k for k in s.ORDER if k!=name))['banks'][-1]
    answers = s.fresh(list(finals.values())+main['banks'])
    score = {k:s.score(v,answers) for k,v in finals.items()}
    for k,path in paths.items():
        score[k].update(paid=path['paid'],bits=path['bits'])
    for k,v in score.items():
        if k.count('/')<2:
            print(k,v['new'],v['old'],v['right'],v['wrong'],v.get('paid'),v.get('bits'),v['found'])
    print('orders',Counter(v['new'] for k,v in score.items() if k.count('/')==3))
    stages = []
    for name,bank in zip(s.ORDER,main['banks'],strict=True):
        events = [v for v in main['events'] if v['source']==name]
        stages.append(dict(source=name,status=dict(Counter(v['status'] for v in events)),
                           calls=sum(v['calls'] for v in events),
                           clean=s.score(bank,answers),raw=s.score(bank,answers,data[name])))
        print(name,stages[-1]['status'],stages[-1]['calls'],stages[-1]['clean']['right'],stages[-1]['raw']['right'])
    return dict(scores=score,stages=stages,events=main['events']),main['banks'][-1]


if __name__=='__main__':
    report,bank = run()
    for path,obj in [(ROOT/'reserve.json',report),(ROOT/'reserve_student.json',bank)]:
        raw = e.encode(obj)+b'\n'
        if sys.argv[1:]==['--record']:
            path.write_bytes(raw)
        elif path.read_bytes()!=raw:
            raise ValueError('different replay')
