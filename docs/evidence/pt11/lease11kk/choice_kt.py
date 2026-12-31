"""One observed reward per action. Other outcomes stay in the scorer."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from math import exp
from pathlib import Path
from random import Random
import runpy
import sys

KS = runpy.run_path(str(Path(__file__).with_name('report_ks.py')))
VARIANTS = ('learned','random','carry','full','majority')


class Advisor:
    def __init__(self, variant, seed, rep):
        if variant not in VARIANTS:
            raise ValueError('unknown advisor')
        self.variant = variant
        self.rng = Random(f'kt-{seed}-{rep}')
        self.revision = None
        self.log = [0.]*3
        self.open = {}
        self.step = 0

    def choose(self, revision, choices):
        if (len(choices)!=3 or any(type(k) is not int or not 0<=k<8 for k in choices)
                or not revision):
            raise ValueError('invalid advice')
        if self.revision != revision and self.variant!='carry':
            self.log = [0.]*3
        self.revision = revision
        sums = defaultdict(float)
        for k,w in zip(choices,self.log,strict=True):
            sums[k] += exp(w-max(self.log))
        if self.variant=='majority':
            action = min(sums, key=lambda a:(-sums[a],a))
            p = 1.
        else:
            u,limit = self.rng.random(),0.
            for action in sorted(sums):
                p = .75*sums[action]/sum(sums.values())+.25/len(sums)
                limit += p
                if u < limit:
                    break
        self.open[self.step] = (revision,tuple(choices),action,p)
        self.step += 1
        return action

    def feedback(self, step, hits):
        if type(step) is not int or step not in self.open:
            raise ValueError('unknown reward')
        rev,choices,action,p = self.open[step]
        inspected = set(choices) if self.variant=='full' else {action}
        if (type(hits) is not dict or set(hits)!=inspected or
                any(type(k) is not int or type(n) is not int or not 0<=n<=16 for k,n in hits.items())):
            raise ValueError('incorrect feedback channel')
        del self.open[step]
        if self.variant in ('random','majority') or (rev != self.revision and self.variant!='carry'):
            return
        for i,k in enumerate(choices):
            if k in hits:
                self.log[i] += (hits[k]/16-.5)/(8*(1 if self.variant=='full' else p))


def observe(row, actions):
    return {i:row['own']+row['effects'][i][0]-row['effects'][i][1] for i in actions}


def play(rows,seed,rep,lag,variant):
    advisor = Advisor(variant,seed,rep)
    due = []
    actions = []
    for t,row in enumerate(rows):
        choices = (row['picks'][0],row['picks'][2],0)
        k = advisor.choose(row['mode'],choices)
        actions.append(k)
        active = set(choices) if variant=='full' else {k}
        due.append(observe(row,active))
        if t>=lag:
            advisor.feedback(t-lag,due[t-lag])
    for t in range(max(0,len(rows)-lag),len(rows)):
        advisor.feedback(t,due[t])
    return actions,sum(len(q)-1 for q in due)*16


def run(folder):
    table = KS['read'](folder)
    runs = []
    for seed,mode,lag,variant in product(KS['SCHOOLS'],KS['MODES'],(0,2),VARIANTS):
        rows = KS['stream'](table,seed,mode)
        path = []
        correct = repairs = harms = checks = 0
        for rep in range(32):
            actions,extra = play(rows,seed,rep,lag,variant)
            # Separate score. Never return repairs or harms to the learner.
            for row,i in zip(rows,actions,strict=True):
                good,bad = row['effects'][i]
                correct += row['own']+good-bad
                repairs += good
                harms += bad
            checks += extra
            path.extend(actions)
        runs.append(dict(seed=seed,mode=mode,lag=lag,variant=variant,
                         path=sha256(bytes(path)).hexdigest(),totals=[correct,repairs,harms,checks]))
    return dict(schema='vw-bandit-1',published=0,ks=sha256((folder/'ks.json').read_bytes()).hexdigest(),
                runs=runs)


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
    print(json.dumps(run(folder),separators=(',',':'),sort_keys=True))
