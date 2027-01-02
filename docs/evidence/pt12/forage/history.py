"""N9. Learn from earlier lessons. Never ask for a correct target word."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from vibeweights import forage12 as f
import exam
import study as s
import transfer

ROOT = Path(__file__).resolve().parent


def probe(own,pool,ask):
    """Student sees only form inputs and this host's eight completions."""
    predictions = {x:f.confidence(own,x) for x in pool}
    least = sorted(pool,key=lambda x:(predictions[x][1],x))[:8]
    words = f.pick(pool,least,8)
    pairs = [(x,ask(x)) for x in words]
    student = f.add(own,pairs)
    unasked = set(pool)-set(words)
    count = sum(row['*'] for row in own.values())
    diff = sum(predictions[x][0]!=y for x,y in pairs)
    features = [
        1, int(not own),count/(count+4),len(own)/(len(own)+1),
        sum(v for _,v in predictions.values())/(1024*len(pool)),
        diff/len(pairs),sum(not y for _,y in pairs)/len(pairs),
        sum(f.transform(x,y) is not None for x,y in pairs)/len(pairs),
        len(student.keys()-own.keys())/len(pairs),
        sum(f.predict(student,x)!=predictions[x][0] for x in unasked)/len(unasked),
        sum(f.confidence(student,x)[1] for x in unasked)/(1024*len(unasked)),
        sum(f.predict(student,x)==y for x,y in pairs)/len(pairs)]
    return dict(pairs=pairs,features=features)


def complete(own,pool,ask,pilot):
    pairs = pilot['pairs']
    paid = {x for x,_ in pairs}
    return f.add(own,pairs+[(x,ask(x)) for x in pool if x not in paid])


def history(hosts):
    rows = {}
    for task,pool in s.POOLS.items():
        for n in (0,4,8,12):
            own = f.add({},exam.SEED[task][:n])
            rehearsal = f.add(own,[(x,f.predict(own,x)) for x in pool])
            for name,answers in hosts.items():
                def ask(x):
                    return answers[task,x]
                pilot = probe(own,pool,ask)
                new = complete(own,pool,ask,pilot)
                changes = [f.compare(a,new,exam.AUDIT[task]) for a in (own,rehearsal)]
                targets = [min(plus-cost*minus for plus,minus in changes) for cost in (1,4)]
                rows[task,name,n] = pilot['features'],targets
    return rows


def fit(rows,task,name):
    allowed = [key for key in rows if key[0]!=task and key[1]!=name]
    if len(allowed)!=36:
        raise ValueError('incomplete blocked history')
    x,y = (np.array(items,dtype=float) for items in zip(*(rows[k] for k in allowed),strict=True))
    return np.linalg.solve(x.T@x+np.eye(x.shape[1]),x.T@y)


def decide(own,pool,ask,weights,policy):
    if policy=='empty' and own or policy=='keep':
        return own,None
    pilot = probe(own,pool,ask)
    values = np.round(pilot['features']@weights,8).tolist()
    if policy in ('learn','safe') and values[int(policy=='safe')]<=0:
        return own,values
    if policy=='different' and not pilot['features'][5]:
        return own,values
    return complete(own,pool,ask,pilot),values


def run(hosts):
    past = history(hosts)
    frozen = {}
    rows = {}
    for t,name,n in past:
        own = f.add({},exam.SEED[t][:n])
        weights = fit(past,t,name)
        for policy in ('keep','empty','always','different','learn','safe'):
            seen = set()
            def ask(x):
                if x in seen or x not in s.POOLS[t]:
                    raise ValueError('bad question')
                seen.add(x)
                return hosts[name][t,x]
            candidate,values = decide(own,s.POOLS[t],ask,weights,policy)
            key = f'{t}/{name}/{n}/{policy}'
            frozen[key] = dict(own=own,trial=candidate,local=own,rehearsal=own,choice={})
            rows[key] = dict(prediction=values,calls=len(seen))
    answers = transfer.cold(frozen)
    summary = {}
    for key,out in answers.items():
        t,name,n,policy = key.split('/')
        def hits(k):
            return {i for i,(p,(_,y)) in enumerate(zip(out[k],exam.TEST[t],strict=True)) if p==y}
        a,b = hits('own'),hits('trial')
        stats = dict(right=len(b),gain=len(b-a),loss=len(a-b),calls=rows[key]['calls'])
        rows[key].update(stats)
        for band in ('all','prior' if int(n) else 'empty'):
            summary.setdefault(band,{}).setdefault(policy,Counter()).update(stats)
    for band,data in summary.items():
        for policy,stats in data.items():
            print(band,policy,dict(stats))
    return dict(rows=rows,summary=summary)


if __name__=='__main__':
    data = f.encode(run(s.source()))+b'\n'
    path = ROOT/'history.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('changed results')
