"""Recompute FZ choices, sizes, costs and delayed rewards without importing FT or FZ."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

PIN = '0d4cda1c2a60b76d8a9c3d8c1d84c238ee10b4936444985616cb76faead03276'
WORDS = ['wartung','betrieb','diagnose','einsatz']
WORLDS = ['aligned','mixed','opposite']
ARMS = ['local','table','random','swapped','full','selected']


def wire(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def scenes(seed, stage, world, n):
    rng = Random(f'fz-scene-{stage}-{seed}')
    for i in range(n):
        j = i%4
        late = (j>=2) != (stage=='exam')
        primary = ((seed//2+j)%2 + (world=='opposite' or (world=='mixed' and j<2))
                   + (rng.randrange(8)==0)) % 2
        gains = [int(rng.randrange(4)>0)*(3 if a==primary else 1) for a in range(2)]
        yield WORDS[j], 'morgen' if late else 'heute', gains


def learn(seed, stage, world='aligned'):
    rng = Random(f'fz-paid-{stage}-{seed}')
    weights, sums, counts = Counter(), Counter(), Counter()
    for word,time,returns in scenes(seed,stage,world,32 if stage=='donor' else 8):
        choice = rng.randrange(2)
        reward = returns[choice]
        for k in (word,time):
            weights[k] += (-1)**choice*reward
        sums[word,choice] += reward
        counts[word,choice] += 1
    table = {w:int(sums[w,1]/max(counts[w,1],1)>sums[w,0]/max(counts[w,0],1)) for w in WORDS}
    return weights,table


def make_row(seed,world):
    local,table = learn(seed,'local',world)
    donor,_ = learn(seed,'donor')
    peer,_ = learn(seed,'peer')
    chosen = sorted(WORDS,key=lambda w:(abs(local[w]),w))[:2]
    arbitrary = Random(f'fz-selection-{seed}').sample(WORDS,2)
    a,b = chosen
    ordered = [(word,donor[word]) for word in chosen]
    packets = [[(k,donor[k]) for k in arbitrary], [(a,donor[b]),(b,donor[a])],
               [(w,donor[w]) for w in WORDS], ordered]
    sizes = [len(wire(['ft-delta-1',sorted(p)])) for p in packets]
    heads = [local,None]
    for changes in packets:
        merged = local.copy()
        merged.update(dict(changes))
        heads.append(merged)
    store = ['ft-store-1',f'fz-{seed}-{world}',sorted(local.items()),[['A',sorted(ordered)]],[]]
    app = ['ft-head-1',sorted(heads[-1].items())]
    info = [chosen,arbitrary,sizes,len(wire(store)),len(wire(app)),int(heads[-1]!=local),
            int(any(peer[k] for k in WORDS))]
    choices,totals = [],[]
    cases = list(scenes(seed,'exam',world,16))
    for head in heads:
        plan = [table[w] if head is None else int(head[w]+head[t]<0) for w,t,_ in cases]
        right = sum(gains[q] for (_,_,gains),q in zip(cases,plan))
        possible = sum(sum(g) for _,_,g in cases)
        totals.append([right,possible-right,80-possible,32])
        choices.append([('geprueft','freigegeben')[i] for i in plan])
    moves = [sum(x!=y for x,y in zip(row,choices[0])) for row in choices]
    return dict(seed=seed,world=world,transfer=info,totals=totals,changed=moves),choices


def rebuild():
    rows, plans, summary = [], [], {}
    for seed in range(12001,12017):
        for world in WORLDS:
            row,plan = make_row(seed,world)
            rows.append(row)
            plans.append(plan)
    for world in WORLDS:
        diffs = {}
        for j,key in enumerate(ARMS[:-1]):
            delta = [r['totals'][5][0]-r['totals'][j][0] for r in rows if r['world']==world]
            diffs[key] = [sum(delta),sum(x>0 for x in delta),sum(x<0 for x in delta)]
        summary[world] = dict(diffs=diffs,passed=all(d>0 and w>l for d,w,l in
                                                    (diffs[k] for k in ARMS[:4])))
    return dict(arms=ARMS,schema='vw-fz-1',fields=['right','lost','silent','contacts'],
                rows=rows,replay=sha256(wire(plans)).hexdigest(),summary=summary,
                costs=dict(donor=64,local=16,peer=16),passed=all(s['passed'] for s in summary.values()))


def main():
    raw = Path(__file__).with_name('partial11fz.json').read_bytes()
    expected = wire(rebuild())+b'\n'
    if raw != expected or sha256(raw).hexdigest()!=PIN:
        raise ValueError('inconsistent FZ evidence')
    print('FZ: 48 paired trials, 4608 questions, SHA and independent reconstruction agree')


if __name__=='__main__':
    main()
