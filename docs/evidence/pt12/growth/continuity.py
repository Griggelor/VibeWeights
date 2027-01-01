"""Evaluate continuing learning with no replayed host contacts."""
from collections import Counter
import itertools
import json
from pathlib import Path
from random import Random
import sys
import study as s
import active
import stream
from vibeweights import growth12 as g

ROOT = Path(__file__).resolve().parent


def lesson(order,hosts,extra):
    checkpoints = [{} for _ in order]
    counts = [0 for _ in order]
    training_bytes = [0 for _ in order]
    transcripts = {}
    for i,task in enumerate(s.TASKS):
        seen = set()
        def ask(x):
            if x in seen or x not in s.TEACH+extra:
                raise ValueError('invalid query')
            seen.add(x)
            return s.exam.label(task,x)
        incoming = ((k,hosts[k]['deltas'][24*i:24*(i+1)]) for k in order)
        for j,state in enumerate(stream.replay(s.TEACH,extra,incoming,ask)):
            checkpoints[j][task] = state['child']
            counts[j] += len(state['labels'])
            training_bytes[j] += len(g.encode(state))
            transcripts[task] = state['labels']
    return checkpoints,counts,training_bytes,transcripts


def score(stages,qs,cold=None):
    results = []
    previous = {t:[None]*len(qs) for t in s.TASKS}
    for stage in stages:
        out = {}
        for task in s.TASKS:
            head = stage.get(task)
            if head is None:
                out[task] = [None]*len(qs)
            elif cold is not None:
                out[task] = cold[g.digest(head)]
            else:
                out[task] = [g.infer(head,x) for x in qs]
        marks = s.exam.score(out,qs)
        row = {k:sum(r[k] for r in marks.values()) for k in ('right','wrong','blank')}
        row['lost'] = row['gained'] = 0
        for t in s.TASKS:
            for x,a,b in zip(qs,previous[t],out[t],strict=True):
                y = s.exam.label(t,x)
                row['lost'] += a==y and b!=y
                row['gained'] += a!=y and b==y
        row.update(nonzero=sum(g.size(m) for m in stage.values() if m),bytes=len(g.encode(stage)))
        results.append(row)
        previous = out
    return results


def run():
    hosts = {k:s.read(k) for k in s.SOURCES}
    series = {order:lesson(order,hosts,s.CHECK) for order in itertools.permutations(hosts)}
    cells = {g.digest(cell):cell for run in series.values() for stage in run[0]
             for cell in stage.values() if cell is not None}
    cold = s.evaluate_later(cells)
    results = {}
    for order,(stages,counts,storage,_) in series.items():
        rows = score(stages,s.TEST,cold)
        results['/'.join(order)] = [dict(**r,bits=c,training_bytes=b)
                                   for r,c,b in zip(rows,counts,storage,strict=True)]
    print('primary',results['/'.join(hosts)])
    print('order',sorted(Counter(rows[-1]['right'] for rows in results.values()).items()))
    other = []
    for seed in range(121200,121232):
        inputs = s.CHECK+s.TEST
        groups = [inputs[i:i+2] for i in range(0,40,2)]
        Random(seed).shuffle(groups)
        q = sum(groups,[])
        extra,exam = q[:8],q[8:]
        stages,counts,_,_ = lesson(tuple(hosts),hosts,extra)
        row = {'stream': [score(stages,exam)[-1]['right'],counts[-1]]}
        for name in ['local','four',*hosts]:
            total = 0
            panel = {}
            for i,t in enumerate(s.TASKS):
                keys = [] if name=='local' else list(hosts) if name=='four' else [name]
                values = [hosts[k]['deltas'][24*i:24*(i+1)] for k in keys]
                trial = active.learn(s.TEACH,extra,values,lambda x:s.exam.label(t,x))
                total += len(trial['trace'])
                panel[t] = trial['head']
            row[name] = [score([panel],exam)[0]['right'],total]
        other.append(row)
    for k in other[0]:
        print(k,sum(r[k][0] for r in other),sum(r[k][1] for r in other))
    stages,_,_,transcript = series[tuple(hosts)]
    return dict(results=results,repeats=other,stages=stages,transcript=transcript)


if __name__=='__main__':
    data = g.encode(run())+b'\n'
    path = ROOT/'continuity.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('continuity changed')
