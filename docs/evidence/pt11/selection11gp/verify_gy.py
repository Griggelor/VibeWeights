"""Rebuild private FT classrooms and check exact optimality by enumeration."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).parent
gs = runpy.run_path(str(HERE/'verify_gs.py'))
wire = gs['wire']
KINDS = ['skip','one','teach','import','check']
ARMS = ['local','joint','equal','ratio','frozen','no_check','own','matched','withdrawn']
WORLDS = gs['WORLDS']


def check(ok):
    if not ok:
        raise ValueError('inconsistent GY experiment')


def strongest(options,budget):
    # For any fixed split, only each best proposal at each price can win.
    best = []
    for bids in options:
        costs = []
        for c in range(3):
            eligible = [q[4] for q in bids if q[3]==c]
            if eligible:
                costs.append((c,max(eligible)))
        best.append(costs)
    return max((sum(q[1] for q in path),-sum(q[0] for q in path))
               for path in product(*best) if sum(q[0] for q in path)<=budget)


def verify_group(seed,cap,group,head,model):
    worlds = Random(f'GY-sites-{seed}').sample(WORLDS,4)
    check([w for w,_ in group]==worlds)
    old,now,selected,replay = [],[],[],[]
    for i,(world,events) in enumerate(group):
        s = seed+i
        state,initial = gs['workshop'](s,world,head)
        offers = gs['quotes'](state,model)
        old.append(gs['quotes']((*state[:3],(2,2,2,2)),model))
        now.append(offers)
        chosen,actions = [],[]
        for j,(arm,event) in enumerate(zip(ARMS,events,strict=True)):
            kind,idx,price,used = event[:4]
            q, = [b for b in offers if KINDS[kind]==b[0] and idx==b[1]]
            check(q[3]==price)
            weights,imported,lessons = gs['step'](s,state,initial,head,model,q)
            check(int(imported is not None)==used)
            if arm=='withdrawn':
                check(event[:4]==events[1][:4])
                weights = gs['values'](head,initial+lessons)
            if arm=='matched':
                check(q[3]==chosen[1][3] and q==max((p for p in offers if p[3]==q[3]
                                                  and p[0] in ('skip','teach','one')),key=lambda p:p[4]))
            if arm=='local':
                check(kind==0)
            if arm=='equal':
                check(q==gs['best'](state,model,1+int(i<cap-4)))
            if arm=='own':
                check(kind<3)
            if arm=='no_check':
                check(kind!=4)
            chosen.append(q)
            actions.append([int(value<0) for value,count in zip(weights,state[-1],strict=True)
                            for _ in range(count)])
        check(wire(gs['evaluate'](s,state[-1],actions))==wire([x[4:] for x in events]))
        selected.append(chosen)
        replay.extend(actions)
    for j in range(len(ARMS)):
        check(sum(m[j][3] for m in selected)<=cap)
    for j,book,types in ((1,now,KINDS),(4,old,KINDS),(5,now,KINDS[:4]),(6,now,KINDS[:3])):
        options = [[q for q in menu if q[0] in types] for menu in book]
        picks = [menu[now[i].index(selected[i][j])] for i,menu in enumerate(book)]
        check((sum(q[4] for q in picks),-sum(q[3] for q in picks))==strongest(options,cap))
    greedy = [menu[0] for menu in now]
    left = cap
    options = [(i,q) for i,menu in enumerate(now) for q in menu if q[4]>0]
    for i,q in sorted(options,key=lambda e:(-Fraction(e[1][4],e[1][3]),e[1][3])):
        if greedy[i][0]=='skip' and q[3]<=left:
            greedy[i] = q
            left -= q[3]
    check(greedy==[r[3] for r in selected])
    return replay


def verify():
    data = json.loads((HERE/'grants11gy.json').read_bytes())
    raw = (HERE/'inquiry11gs.json').read_bytes()
    check(sha256(raw).hexdigest()==gs['PIN']==data['model'])
    check(data['arms']==ARMS and data['kinds']==KINDS and data['schema']=='vw-grants-1' and data['published']==0)
    head,model = gs['gg']['fit'](),json.loads(raw)['model']
    answers,results = [],{}
    for (s,c),(seed,cap,group) in zip(product(range(38000,38512,4),(4,6)),data['rows'],strict=True):
        check((s,c)==(seed,cap))
        answers.extend(verify_group(s,c,group,head,model))
    check(gs['digest'](answers)==data['replay'])
    for c in (4,6):
        trials = [g for _,cap,g in data['rows'] if cap==c]
        scores,costs,diffs = [],[],{}
        for j,arm in enumerate(ARMS):
            scores.append(sum(h[j][5] for g in trials for _,h in g))
            costs.append(sum(h[j][2] for g in trials for _,h in g))
            if arm not in ('joint','withdrawn'):
                delta = [sum(h[1][5]-h[j][5] for _,h in g) for g in trials]
                diffs[arm] = [sum(delta),sum(x>0 for x in delta),sum(x<0 for x in delta)]
        worlds = {w:sum(h[1][5]-h[0][5] for g in trials for a,h in g if w==a) for w in WORLDS}
        ok = all(d>0 and w>l for d,w,l in diffs.values()) and all(x>=0 for x in worlds.values())
        results[str(c)] = dict(right=scores,spent=costs,diffs=diffs,worlds=worlds,passed=ok)
    check(wire(results)==wire(data['summary']) and data['passed'] is all(x['passed'] for x in results.values()))
    print('GY: 256 group allocations, 73728 decisions and isolated heads verified')


if __name__=='__main__':
    verify()
