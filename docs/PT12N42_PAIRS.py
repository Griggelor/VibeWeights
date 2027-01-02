"""Post hoc paired analysis on the already frozen streams. No policy selection."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/'evidence'/'pt12'/'arena'))
import trial as t


def compare():
    parent = t.student()
    counts = Counter()
    groups = {}
    seen = []
    for seed in t.SEEDS['new']:
        for case in t.worlds.cases(seed):
            states = [t.course(parent,case.live(),case.value,m) for m in ('n34','active')]
            seen.append((case,states))
    finals = t.detached(parent,[state[1] for case,states in seen for state in states],
                        [case.exam() for case,states in seen for state in states])
    for i,(case,(old,new)) in enumerate(seen):
        for label,rows,before,after in [('live',case.live(),old[0],new[0]),
                                       ('exam',case.exam(),finals[2*i],finals[2*i+1])]:
            tally = groups.setdefault((label,case.kind),Counter())
            diff = 0
            for x,v,w in zip(rows,before,after,strict=True):
                y = case.value(x)
                delta = int(v!=y)-int(w!=y)
                diff += delta
                verdict = ('same','gain','loss')[delta]
                counts[label,verdict] += 1
                tally[verdict] += 1
            counts[label,'worlds',('tie','win','loss')[(diff>0)-(diff<0)]] += 1
    for key,c in sorted(groups.items()):
        print(*key,c['gain'],c['loss'])
    for k in ('live','exam'):
        print(k,'gain/loss',counts[k,'gain'],counts[k,'loss'],'worlds win/tie/loss',
              *[counts[k,'worlds',v] for v in ('win','tie','loss')])


if __name__=='__main__':
    compare()
