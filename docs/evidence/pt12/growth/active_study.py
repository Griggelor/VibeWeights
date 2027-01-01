"""Closed comparison after the first experiment. Never uses the exam for teaching."""
from collections import defaultdict
from pathlib import Path
from random import Random
import json
import sys

import study as s
import active
from vibeweights import growth12 as g

ROOT = Path(__file__).resolve().parent


def run(hosts,extra,exam,primary):
    if len(set(s.TEACH+extra+exam))!=64 or len(exam)!=32:
        raise ValueError('overlap')
    order = list(hosts)
    trials = {}
    models = {}
    for i,task in enumerate(s.TASKS):
        streams = {key:obj['deltas'][24*i:24*(i+1)] for key,obj in hosts.items()}
        variants = {'local':[], 'four':order, 'directed':order, 'shifted':order}
        if primary:
            variants.update({'static':[], 'static_four':order, **{k:[k] for k in order}})
        for name,who in variants.items():
            lines = [streams[k] for k in who]
            if name=='shifted':
                lines = [row[5:]+row[:5] for row in lines]
            def ask(x):
                if x not in s.TEACH+extra or x in exam:
                    raise ValueError('exam leakage')
                return s.exam.label(task,x)
            trial = active.learn(s.TEACH,extra,lines,ask,fixed=name.startswith('static'),
                                 directed=name=='directed')
            if len(set(t['x'] for t in trial['trace']))!=len(trial['trace']):
                raise ValueError('reused feedback')
            trials.setdefault(name,{})[task] = trial
            for obj in [trial['initial']]+[r['head'] for r in trial['trace']]:
                if obj is not None:
                    models[g.digest(obj)] = obj
    if primary:
        if exam!=s.TEST:
            raise ValueError('unexpected test')
        answers = s.evaluate_later(models)
    else:
        answers = {k:[g.infer(m,x) for x in exam] for k,m in models.items()}
    report = {}
    for name,panel in trials.items():
        curve = []
        for n in (0,2,4,6,8):
            out = {}
            bits = 0
            for task,trial in panel.items():
                path = [trial['initial']]+[r['head'] for r in trial['trace'][:n]]
                bits += len(path)-1
                out[task] = answers.get(g.digest(path[-1]),[None]*len(exam))
            scores = s.exam.score(out,exam)
            curve.append([sum(row[k] for row in scores.values()) for k in ('right','wrong','blank')]+[bits])
        report[name] = dict(curve=curve,by_task=scores,
                            comparisons=sum(t['examined'] for t in panel.values()))
    return report,trials


def measure():
    hosts = {k:s.read(k) for k in s.SOURCES}
    main,records = run(hosts,s.CHECK,s.TEST,True)
    for k,row in main.items():
        print(k,row['curve'],row['comparisons'])
    repeats = []
    for seed in range(121200,121232):
        inputs = s.CHECK+s.TEST
        # Keep complementary pairs together as in the original split.
        groups = [inputs[i:i+2] for i in range(0,40,2)]
        Random(seed).shuffle(groups)
        q = sum(groups,[])
        report,_ = run(hosts,q[:8],q[8:],False)
        repeats.append({k:row['curve'] for k,row in report.items()})
    for k in repeats[0]:
        summary = [sum(row[k][-1][i] for row in repeats) for i in range(4)]
        changes = [row[k][-1][0]-row['local'][-1][0] for row in repeats]
        print(k,summary,'wins/ties/losses',sum(x>0 for x in changes),changes.count(0),sum(x<0 for x in changes))
    return dict(main=main,repeats=repeats,trace=records['four'])


if __name__=='__main__':
    data = g.encode(measure())+b'\n'
    path = ROOT/'followup.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('followup changed')
