"""Frozen GP2 weights with changes to the task, never to the receiver."""
from dataclasses import replace
import json
from pathlib import Path
from random import Random

import fusion11gp2 as f

gp = f.gp
PIN = 'cc4ef8ed39f85f700d0e4477b5f1f17333c94a786b885b506392b38357e56b22'
WORLDS = ('partial','unrelated','one_bad')
ARMS = ('target','uniform','same_gh','learned')


def packets(seed,world,data):
    slots,truth = data[:2]
    market = {}
    for i,source in enumerate(gp.SOURCES):
        donor = {}
        for word,x in truth.items():
            rng = Random(f'gp2-{world}-{seed}-{i}-{word}')
            if world=='unrelated':
                v = gp.gh.pattern(rng.randrange(512))
            elif world=='partial':
                v = tuple(-z if rng.randrange(5)==0 else z for z in x)
            elif world=='one_bad':
                v = tuple(-z for z in x) if seed%2==i else x
            else:
                raise ValueError('unknown distortion')
            donor[word] = v
        raw = gp.lab.train_export(seed,'aligned',slots,donor,i,gp.WORDS)
        for word,v in gp.gm.Head.restore(raw,gp.pin(raw)).weights:
            market[source,word] = gp.gm.Head.build({word:v}).pack()
    return market


def run():
    raw = Path(__file__).with_name('fusion11gp2.json').read_bytes()
    if gp.pin(raw)!=PIN:
        raise ValueError('changed training file')
    weights = tuple(json.loads(raw)['weights'])
    jobs,rows,expected = [],[],[]
    for seed in range(24384,24512):
        data = gp.materials(seed)
        tasks = data[-1]
        for world in WORLDS:
            market = packets(seed,world,data)
            stages = f.paid(data,market)[0]
            heads = list(gp.branch(data,market,'target')[0])
            heads.extend(s.head() for s in stages)
            heads.extend(replace(s,mode='gh').head() for s in stages)
            heads.extend(f.combine(s,weights) for s in stages)
            jobs.append(gp.lab.job(heads,tasks))
            expected.append([h.solve(tasks) for h in heads])
            rows.append([seed,world])
    answers,replay = gp.lab.restart(jobs)
    if f.wire(answers)!=f.wire(expected):
        raise ValueError('changed decisions')
    for row,(_,tasks),plans in zip(rows,jobs,answers,strict=True):
        goals = [int(f.dot(gp.gh.target(row[0],w),x)<0) for w,x in tasks]
        row.append(gp.scores(goals,plans))
    return dict(schema='vw-fusion-transfer-1',published=0,source=PIN,arms=ARMS,
                rows=rows,replay=replay)


if __name__=='__main__':
    print(f.wire(run()).decode())
