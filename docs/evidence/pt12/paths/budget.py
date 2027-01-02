"""Spend a shared lesson budget based on predicted future improvements."""
import json
import random
import sys
import numpy as np
import grow as e
from grow import s,z,g,ROOT


def features(obj):
    r = obj.contest()
    used = {x for _,x,_,_ in obj.history}
    fresh = [x for x in obj.keys if x not in used]
    votes = np.array([[g.infer(h,x) for x in fresh] for h in r.heads])
    diff = np.mean(votes!=votes[r.winner])
    errors = np.array(r.mistakes)/max(1,r.count-4)
    return [1.,r.count/32,float(diff),float(np.mean(np.ptp(votes,axis=0))),
            float(errors.min()),float(errors.max()),r.errors[0]/r.count,
            int(r.winner==0),int(obj.decision().head is None)]


def advance(obj,judge,n):
    for _ in range(n):
        token,x = obj.issue()
        obj.reply(token,judge(x))


def value(training):
    # No final evaluations, including those from previous series, enter the fit.
    rows,targets = [],[]
    for obj,judge in training:
        advance(obj,judge,8)
        for t in range(8,28,4):
            rows.append(features(obj))
            before = obj.contest().head
            advance(obj,judge,4)
            after = obj.contest().head
            used = {x for _,x,_,_ in obj.history}
            free = [x for x in obj.keys if x not in used]
            targets.append(sum((g.infer(after,x)==judge(x))-(g.infer(before,x)==judge(x))
                               for x in free)/len(free))
    X = np.array(rows)
    return np.linalg.solve(X.T@X+np.eye(X.shape[1]),X.T@targets).round(9).tolist()


def cohort(tasks,params):
    for tr,extra,lines,judge,_ in tasks:
        yield z.Growth(tr,extra,lines,params),judge


def spend(students,rule,w,seed=0):
    # No access to unrequested labels in the decision. Resolve ties by load.
    rng = random.Random(seed)
    trace = []
    for obj,judge in students:
        advance(obj,judge,8)
    for _ in range(len(students)*2):
        options = []
        for i,(obj,_) in enumerate(students):
            count = len(obj.history)
            if count>=28:
                continue
            x = features(obj)
            if rule=='uniform':
                score = 0.
            elif rule=='value':
                score = round(sum(a*b for a,b in zip(w,x,strict=True)),8)
            elif rule=='disagree':
                score = x[2]
            elif rule=='random':
                score = rng.random()
            else:
                raise ValueError('bad spending rule')
            options.append((score,-count,-i))
        _,_,index = max(options)
        obj,judge = students[-index]
        advance(obj,judge,4)
        trace.append(-index)
    if sum(len(obj.history) for obj,_ in students)!=16*len(students):
        raise ValueError('unequal budget')
    return trace


def study(name,w,params):
    data = list(e.follow() if name=='later' else s.tasks(name))
    cells,plans = {},{}
    for rule in ('value','uniform','disagree','random'):
        for seed in range(4 if rule=='random' else 1):
            students = list(cohort(data,params))
            order = spend(students,rule,w,seed)
            ids = []
            for obj,_ in students:
                head = obj.contest().head
                ids.append(g.digest(head))
                cells[ids[-1]] = head
            plans[rule+str(seed)] = dict(order=order,ids=ids,budget=[len(o.history) for o,_ in students])
    exam = data[0][-1]
    cold = s.old.s.evaluate_later(cells,exam)
    for plan in plans.values():
        hits = [sum(a==data[i][3](x) for a,x in zip(cold[tag],exam,strict=True))
                for i,tag in enumerate(plan['ids'])]
        plan.update(tasks=hits,right=sum(hits))
    print(name,[(k,v['right'],v['budget']) for k,v in plans.items()])
    return plans


if __name__=='__main__':
    params = json.loads((ROOT/'selector.json').read_bytes())
    if sys.argv[1:]==['train']:
        weight = value(pair for name in s.DEV for pair in cohort(s.tasks(name),params[name]['long']))
        s.old.save(ROOT/'value.json',weight)
    else:
        weight = json.loads((ROOT/'value.json').read_bytes())
        for name in sys.argv[1:]:
            s.old.save(ROOT/('budget-'+name+'.json'),study(name,weight,params['new']['long']))
