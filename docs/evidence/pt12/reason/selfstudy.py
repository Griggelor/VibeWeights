"""Independent test of post-detachment practice with a one-bit examiner."""
from collections import Counter
import json
from pathlib import Path
import sys

import exams
import experiment as e
import fresh
from vibeweights import practice12 as p, reason12 as r

MILESTONES = (0,4,8,16,24)


def practice_all(hosts):
    pairs = list(fresh.new_pairs())
    if len(set(pairs))!=192 or Counter(max(len(x),len(y)) for x,y in pairs)!={7:64,13:64,31:64}:
        raise ValueError('invalid test')
    records = []
    cells = {}
    for op in e.OPS:
        for host,data in hosts.items():
            for seed in range(5):
                samples = fresh.split(data[op]['step'],seed)
                expert = e.local(samples)
                prior = [(tuple(map(int,x)),int(y)) for x,y,_ in samples if y is not None]
                def confirm(a,b,guess):
                    if len(a)!=3 or len(b)>3:
                        raise ValueError('review leakage')
                    return exams.third(op,a,b)==guess
                for arm in ('active','fixed','alone'):
                    trial = p.practice(None if arm=='alone' else expert,[] if arm=='alone' else prior,
                                       confirm,seed,arm!='fixed')
                    seen = set()
                    for row in trial['trace']:
                        key = row['a'],row['b']
                        if key in seen or confirm(*key,row['guess'])!=row['accepted']:
                            raise ValueError('invalid feedback trace')
                        seen.add(key)
                    path = [trial['initial']]+[item['cell'] for item in trial['trace']]
                    for cell in path:
                        cells[r.fingerprint(cell)] = cell
                    records.append(dict(op=op,host=host,seed=seed,arm=arm,trial=trial))
    # Neither the generator of new pairs nor their answers are passed to practice.
    predictions = e.cold(list(cells.values()),pairs)
    scores = {}
    for op in e.OPS:
        gold = [exams.third(op,*k) for k in pairs]
        scores[op] = {key:sum(a==b for a,b in zip(row,gold,strict=True))
                      for key,row in zip(cells,predictions,strict=True)}
    for record in records:
        trial = record['trial']
        path = [trial['initial']]+[row['cell'] for row in trial['trace']]
        record['right'] = [scores[record['op']][r.fingerprint(path[min(i,len(path)-1)])]
                           for i in MILESTONES]
    return records


if __name__=='__main__':
    records = practice_all({n:e.read(n) for n in (sys.argv[1:] or e.HOSTS)})
    print(r.encode(records).decode())
