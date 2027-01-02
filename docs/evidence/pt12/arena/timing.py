"""Secondary study. Change only the time at which a lesson is bought."""
from collections import Counter
import sys
import trial as t


class Timer:
    def __init__(self,mode):
        if mode not in ('late','half','pressure','reserve'):
            raise ValueError('unknown schedule')
        self.mode = mode
        self.last = self.reach = t.a.FLOOR
        self.count = self.uncovered = 0

    def observe(self,x):
        self.reach = max(self.reach,*t.s.pair(x))
        self.count += 1
        pos = (self.count-1)%20+1
        if pos==1:
            self.done = False
            self.uncovered = 0
        if self.done:
            return False
        self.uncovered += int(max(x)>self.last)
        if self.mode=='half':
            due = pos==10
        elif self.mode=='pressure':
            due = self.uncovered>=4
        elif self.mode=='reserve':
            due = self.reach*5>=self.last*9
        else:
            due = False
        if not due and pos<20:
            return False
        self.done = True
        self.last = self.reach
        return True


def timer(name):
    if name in ('active','sparse'):
        return t.a.Clock(sparse=name=='sparse')
    return Timer(name)


def run(seeds):
    methods = ('active','sparse','reserve','pressure','late','half')
    data = {}
    totals = {m:Counter() for m in methods}
    for seed in seeds:
        stats = t.measure(seed,methods,timer=timer)
        data[seed] = {m:stats[m]['total'] for m in methods}
        for m in methods:
            totals[m].update(data[seed][m])
    for m,c in totals.items():
        print(m,*[c[k] for k in ('calls','outside','live','live_harm','exam','exam_harm','exact')])
    return t.e.encode(data)+b'\n'


if __name__=='__main__':
    raw = run([3701,3719,3733,3761,3779])
    path = t.ROOT/'timing.json'
    if path.exists() and path.read_bytes().replace(b'\r\n',b'\n')!=raw:
        sys.exit('different results')
    if not path.exists():
        path.write_bytes(raw)
