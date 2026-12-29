"""Summarize paired results directly from GP2 bit masks. No learner imports."""
from pathlib import Path
import json

HERE = Path(__file__).parent


def comparisons(rows,arms,world,stage):
    cases = [row[-1][stage::2] for row in rows if row[1]==world]
    if not cases or len(cases[0])!=len(arms):
        raise ValueError('incomplete trial')
    triples = [[int(h[6:],16) for h in values] for values in zip(*cases,strict=True)]
    learned = triples[-1]
    for j,(arm,masks) in enumerate(zip(arms,triples,strict=True)):
        delta = [x.bit_count()-y.bit_count() for x,y in zip(learned,masks,strict=True)]
        yield (arm,sum(int(case[j][:6],16).bit_count() for case in cases),sum(map(int.bit_count,masks)),
               sum(v>0 for v in delta),sum(v<0 for v in delta),
               sum((y&~x).bit_count() for x,y in zip(learned,masks,strict=True)))


def report(data):
    for world in dict.fromkeys(r[1] for r in data['rows']):
        trials = [r for r in data['rows'] if r[1]==world]
        for stage in range(2):
            print(world,stage,'arm single triple wins losses control_only')
            for result in comparisons(trials,data['arms'],world,stage):
                print(*result)
        lost = [sum((int(r[-1][j][6:],16)&~int(r[-1][j+1][6:],16)).bit_count()
                    for r in trials) for j in range(0,2*len(data['arms']),2)]
        print('lost after teaching',*lost)
        if 'weights' in data:
            print('paid prechecks route',sum(r[3] for r in trials))
            print('paid by learned route',*map(sum,zip(*(r[2] for r in trials),strict=True)))


if __name__=='__main__':
    for name in ('fusion11gp2','stress11gp2'):
        report(json.loads((HERE/(name+'.json')).read_bytes()))
