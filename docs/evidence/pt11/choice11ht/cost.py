"""Indicative CPU time on matched streams. Scope begins after paid preparation."""
from random import Random
from statistics import median
from time import process_time_ns

import anticipate11hx as hx
import choice11ht as ht
from vibeweights.choice11ht import Activity, fuse, project
from vibeweights.specialists11gh import dot, normalized
from vibeweights.transfer11gz import Space


def replay(mode,before,given,visits,truth,beta,router):
    out = []
    for w in ht.WORDS:
        start,offers = before[w],given[w]
        base = fuse(start,offers,beta)
        growing = normalized(base)
        late,log = (),[]
        if mode in ('ht','hx'):
            model = Activity(start,offers,beta,ht.lab.SPACE,ht.hl.LARGE)
        for x in (*visits[w],None):
            if mode=='gp2':
                row = fuse(start+late,offers,beta)
            elif mode=='project':
                row = growing
            elif mode=='wide_hl':
                row = ht.hl.LARGE.update(start,late,offers)[0].row
            elif mode=='ht':
                row = model.router.compile(model.panel)
            else:
                row = router.compile(model.panel,log)
            if x is None:
                out.append(row)
                break
            if mode in ('ht','hx'):
                ticket = model.issue(x)
            answer = int(dot(row,x)<0)
            success = answer==int(dot(truth[w],x)<0)
            if mode in ('ht','hx'):
                model.settle(ticket,(ticket.decision.answer==answer)==success)
                if mode=='hx':
                    log.append(ht.bits((*ticket.votes,answer,success)))
            else:
                lesson = ht.lab.t.Decision(x,answer).observe(success)
                if mode=='project':
                    growing = project(growing,lesson)
                late += (lesson,)
    return out


if __name__=='__main__':
    router = hx.train()
    samples = dict(gp2=[],project=[],wide_hl=[],ht=[],hx=[])
    beta = ht.lab.coefficients()
    for seed in range(24928,24940):
        data,_,before,given,_,visits = ht.prepare(seed,ht.hl.FAMILIES[seed%2])
        for mode in Random(seed).sample(list(samples),len(samples)):
            for method in vars(Space).values():
                if hasattr(method,'cache_clear'):
                    method.cache_clear()
            start = process_time_ns()
            out = replay(mode,before,given,visits,data[1],beta,router)
            samples[mode].append((process_time_ns()-start)/1000000)
            if len(out)!=4 or not all(any(row) for row in out):
                raise ArithmeticError('missing head')
    for key,ms in samples.items():
        print(key,*(round(f(ms),3) for f in (min,median,max)))
