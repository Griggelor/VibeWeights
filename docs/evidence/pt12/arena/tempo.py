"""Alternative causal timings, shared between comparison and offline dialogue."""
from vibeweights import arena12 as a


class Timer:
    def __init__(self,mode):
        if mode not in ('late','half','pressure','reserve'):
            raise ValueError('unknown schedule')
        self.mode = mode
        self.last = self.reach = a.FLOOR
        self.count = self.uncovered = 0

    def observe(self,x):
        self.reach = max(self.reach,*a.s.pair(x))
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
