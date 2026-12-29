"""Independent FS/FW replay from archived truth and demand. Standard library only."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from random import Random


def raw(x):
    return json.dumps(x, separators=(',',':'), sort_keys=True, allow_nan=False).encode()


def check(ok):
    if not ok:
        raise ValueError('inconsistent observation')


def votes(seed, weak, cases):
    result = []
    for i, (group, truth, uses) in enumerate(cases):
        check(type(group) is int and 0 <= group < 12 and type(truth) is int and truth in (0,1)
              and type(uses) is int and uses >= 0)
        r = Random(f'fs-votes-{seed}-{i}')
        shared, kin = r.random() < .045, r.random() < .14
        pair = []
        for pos in (0,1):
            missing, error = r.random() < .1, r.random() < (.32 if pos==weak else .06)
            pair.append(None if missing else truth ^ (error or shared))
        if kin and pair[0] is not None:
            pair[1] = None
        price = r.choice([1,2,4])
        reply = None if r.random() < .13 else truth ^ (r.random() < .075)
        result.append((truth,uses,pair,price,reply))
    return result


def compare(rows, renamed, fw):
    history, series = [], []
    for seed, weak, epoch, cases in rows:
        names = ('a', epoch if renamed else 0)
        data = votes(seed,weak,cases)
        recent = sum(history[-4:], [])
        plans = {}
        def best(prior):
            def quality(name):
                correct = [v[name]==t for t,_,v,_ in prior if v.get(name) is not None]
                return F(sum(correct),len(correct)) if correct else -1
            return names.index(max(names,key=quality))
        for arm,index in [('first',0),('second',1),('overall',best(sum(history,[]))),
                          ('recent',best(recent))]:
            plans[arm] = (set(),[row[2][index] == 1 for row in data])
        for arm in ('value','conflict'):
            counts = Counter()
            right = paid = answered = uses = 0
            for t,n,v,orders in recent:
                right += t
                uses += n
                paid += arm in orders
                answered += orders.get(arm) is not None
                for key,reply in [*v.items(),('third',orders.get(arm))]:
                    if reply is not None:
                        counts[key,t,reply] += 1
            def likelihood(key,t,reply):
                prior = 9 if key=='third' else 4
                return F(counts[key,t,reply]+(prior if t==reply else 1),
                         counts[key,t,0]+counts[key,t,1]+prior+1)
            ratings, odds, conflicts = [], [], []
            for i,(_,_,pair,price,_) in enumerate(data):
                if set(pair)=={0,1}:
                    conflicts.append(i)
                weight = [F(len(recent)-right+1),F(right+1)]
                for k,v in zip(names,pair):
                    if v is not None:
                        for t in (0,1):
                            weight[t] *= likelihood(k,t,v)
                w,r = weight
                odds.append(r/w)
                benefit = sum(max(0,r*likelihood('third',1,v)-4*w*likelihood('third',0,v))
                              for v in (0,1)) - max(0,r-4*w)
                ratings.append(benefit / (r+w) * F((uses+6)*(answered+4),
                                                       (len(recent)+1)*(paid+5)*price))
            order = conflicts if arm=='conflict' else sorted(
                (i for i,x in enumerate(ratings) if x>1),key=ratings.__getitem__,reverse=True)
            selected = set()
            budget = len(data)
            for i in order:
                price = data[i][3]
                if budget >= price:
                    selected.add(i)
                    budget -= price
            if arm=='value':
                plans['free'] = (set(),[x>=4 for x in odds])
            for i in selected:
                reply = data[i][-1]
                if reply is not None:
                    odds[i] *= likelihood('third',1,reply)/likelihood('third',0,reply)
            plans[arm] = (selected,[x>=4 for x in odds])
            if arm=='value' and fw:
                plans['strict'] = (selected,[x>=6 for x in odds])
                plans['disputed'] = (selected,[x>=(6 if i in conflicts else 4)
                                              for i,x in enumerate(odds)])
        history.append([(t,n,dict(zip(names,v)),{k:z for k in ('value','conflict') if i in plans[k][0]})
                        for i,(t,n,v,_,z) in enumerate(data)])
        scores = {}
        for arm,(chosen,keep) in plans.items():
            right = sum(row[1] for i,row in enumerate(data) if keep[i] and row[0])
            wrong = sum(row[1] for i,row in enumerate(data) if keep[i] and not row[0])
            scores[arm] = [right,wrong,sum(x[1] for x in data)-right-wrong,
                           sum(data[i][3] for i in chosen), len(chosen),
                           sum(data[i][4] is None for i in chosen)]
        series.append(scores)
    return series


def summary(series,fw):
    def net(r):
        return r[0]-4*r[1]-r[3]
    tot = {k:list(map(sum,zip(*(s[k] for s in series)))) for k in series[0]}
    def margins(k,b):
        d = sorted(net(s[k])-net(s[b]) for s in series)
        return [sum(d),sum(d[:-2]),sum(x>0 for x in d),sum(x<0 for x in d),d[0],d[-1]]
    comparisons = ('free','recent','overall','conflict')
    dif = {k:margins('value',k) for k in (*comparisons,'first','second')}
    ok = all(min(dif[k][:2])>0 for k in comparisons)
    result = dict(totals=tot,net={k:net(tot[k]) for k in tot},differences=dif,passed=ok)
    if fw:
        strict = {k:margins('strict',k) for k in tot if k!='strict'}
        result.update(strict_differences=strict,fs_passed=ok,
                      passed=(tot['strict'][1] < tot['value'][1]
                              and tot['strict'][1] <= tot['conflict'][1]
                              and strict['value'][0]>=0 and all(strict[k][0]>0 for k in comparisons)))
    return result


def storage(data):
    state = deepcopy(data['basis'])
    sizes, hashes = [], {}
    total = events = checkpoints = 0
    for i in range(257):
        if i:
            e = ['first',f'v{i}',10+i,False,None] if i<256 else ['first','release',266,None,'v255']
            events += len(raw({'e':e}))
            state['events'].append(e)
        encoded = raw(state)
        total += len(encoded)
        if i & (i-1)==0:
            checkpoints += len(encoded)
        if i in (0,8,32,64,128,255,256):
            sizes.append([i,total,events,checkpoints])
            hashes[i] = sha256(encoded).hexdigest()
    check([s[:4] for s in data['sizes']] == sizes)
    check(all(s[4]>=s[2]+s[3] for s in data['sizes']))
    check(data['passed'] is (4*(events+checkpoints)<total))
    check(data['sessions'] == [[i,hashes[i],*([None,'new-evidence'] if i==255 else ['pilot','alias'])]
                              for i in (0,255,255,256,256)])


def verify(d, fw=False):
    mode = 'fw' if fw else 'fs'
    first = 640 if fw else 608
    a,b = Random(mode+'-quality'),Random(mode+'-identity')
    w = e = 0
    check(len(d['rows'])==32)
    for i,row in enumerate(d['rows']):
        w ^= a.random()<.23
        e += b.random()<.16
        check(row[:3]==[first+i,w,e])
    expected = dict(schema=f'vw-{mode}-1',published=0,rows=d['rows'],series={},summary={})
    if not fw:
        storage(d['storage'])
        expected['storage'] = d['storage']
    for k in ('fixed','rename'):
        series = compare(d['rows'],k=='rename',fw)
        expected['series'][k] = series
        expected['summary'][k] = summary(series,fw)
    expected['passed'] = all(x['passed'] for x in expected['summary'].values()) and (
        fw or d['storage']['passed'])
    check(raw(d)==raw(expected))


def main(fw=False):
    file = 'caution11fw.json' if fw else 'sources11fs.json'
    data = json.loads(Path(__file__).with_name(file).read_bytes())
    verify(data,fw)
    paths = [('published',),('passed',),('rows',0,1),('rows',0,2),
             ('rows',0,3,0,2),('summary','fixed','net','overall'),
             ('summary','rename','differences','recent',1),
             ('series','fixed',5,'conflict',3),('series','rename',3,'value',5),
             ('series','fixed',2,'free',0)]
    paths += ([('series','fixed',0,'strict',0),('series','rename',4,'disputed',2)] if fw
              else [('storage','sizes',-1,2),('storage','sessions',3,0)])
    for path in paths:
        changed = deepcopy(data)
        node = changed
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] += 1
        try:
            verify(changed,fw)
        except ValueError:
            continue
        raise ArithmeticError(path)
    print(json.dumps(dict(file=file,starts=len(data['rows']),replays=2,mutations=len(paths))))


if __name__ == '__main__':
    main()
