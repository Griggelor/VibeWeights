"""Private alternating lessons. No exam or teacher pair metadata is visible here."""
import numpy as np
from .course11ak import Pupil

PAUSES = (1, 0, 2)


def teach(mode, seed, train, monitor, plan, restart=False):
    net = Pupil(mode, seed)
    memory = [[],[],[]]
    snapshots = []
    steps = exposures = work = 0
    bounds = (64,112,160,208)
    for r in range(bounds[-1]):
        paused = PAUSES[(r-64)//48] if r >= 64 else None
        for c, (x, y) in enumerate(train):
            if c == paused:
                continue
            if r < 64:
                memory[c].extend(plan[c][r])
            if not memory[c]:
                continue
            if r < 64:
                before = net.error(c,monitor[c])
            rng = np.random.default_rng([seed,c,r,71])
            for _ in range(5):
                sel = rng.choice(memory[c],min(48,len(memory[c])),replace=False)
                net.update(c,x[sel],y[sel])
                exposures += len(sel)
                work += len(sel)*len(net.active(c))
                steps += 1
            if r < 64:
                after = net.error(c,monitor[c])
                net.loss[c] += before-after if mode in ('gain','open') else after
        if r < 64 and (r+1)%4 == 0:
            net.allocate()
        if restart and r in (38,87,135,180):
            net = Pupil.load(net.save())
        if r+1 in bounds:
            snapshots.append(Pupil.load(net.save()))
    return snapshots, dict(parameters=net.p.size, steps=steps, exposures=exposures,
                           visits=work, allocation=[len(net.active(c)) for c in range(3)])
