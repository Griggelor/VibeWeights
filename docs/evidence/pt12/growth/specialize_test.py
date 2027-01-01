"""Exploratory extension using only the original non-exam pool for extra feedback."""
from pathlib import Path
import sys
import json
import numpy as np
from vibeweights import growth12 as g, head12 as h
import study as s
import specialize as sp
import challenge
import challenge_test as trial
import stream

ROOT = Path(__file__).resolve().parent


def check():
    xs = tuple(f'{i:06b}' for i in range(64))
    cells,_,origins = sp.forks(xs)
    for cell,(gate,a,u,b,v) in zip(cells,origins,strict=True):
        for x in xs:
            j,sign = (a,u) if x[gate]=='0' else (b,v)
            if g.infer(cell,x)!=int((2*int(x[j])-1)*sign>0):
                raise ValueError('folding changed function')
    # A parity of four inputs exceeds both classes. Refuse when exhausted.
    y = {x:sum(map(int,x[:4]))%2 for x in xs}
    if sp.continue_learning(xs,y,None,'conflict',64)['child'] is not None:
        raise ValueError('incompatible target accepted')


def evaluate(split,hosts,truth,n):
    teach,extra,exam = split
    keys = teach+extra
    if len(set(keys+exam))!=64:
        raise ValueError('overlap')
    heads = {}
    report = {}
    for i in range(n):
        def ask(x):
            if x not in keys:
                raise ValueError('leak')
            return truth(i,x)
        incoming = [(name,hosts[name]['deltas'][24*i:24*(i+1)]) for name in s.SOURCES]
        start = list(stream.replay(teach,extra,incoming,ask))[-1]
        local = list(stream.replay(teach,extra,[(k,None) for k in s.SOURCES],ask))[-1]
        if len(start['labels'])>8:
            raise ValueError('over budget')
        # Diagnostic ceiling on the full domain. Never used for fitting.
        rows = tuple(keys+exam)
        correct = np.array([2*truth(i,x)-1 for x in rows])
        ceiling = int((g._basis(rows)[1]==correct).sum(axis=1).max())
        for limit in (12,16,24,32):
            for mode in ('parent','conflict','always','ridge','local'):
                history = local if mode=='local' else start
                policy = {'ridge':'always','local':'conflict'}.get(mode,mode)
                rec = sp.continue_learning(keys,history['labels'],ask,policy,limit)
                if mode=='ridge':
                    rec.update(child=h.fit(list(rec['labels'].items()),'hidden'),origin=None,
                               work=None,forked_at=None)
                if rec['child'] is not None:
                    heads[g.digest(rec['child'])] = rec['child']
                rec.update(parent_ceiling=ceiling)
                report.setdefault(f'{mode}/{limit}',[]).append(rec)
    cold = s.evaluate_later(heads,exam)
    for name,panel in report.items():
        for i,r in enumerate(panel):
            out = cold.get(g.digest(r['child']),[None]*len(exam))
            if name.startswith('ridge/'):
                # The last decimal of LAPACK solutions can vary by CPU. Seal all
                # 64 predictions, including the actual isolated exam outputs.
                cell = r.pop('child')
                r['function_sha256'] = g.digest([g.infer(cell,x) for x in keys]+out)
            elif name not in ('conflict/12','conflict/16','conflict/32'):
                r['child'] = g.digest(r['child'])
            r['hits'] = sum(y==truth(i,x) for x,y in zip(exam,out,strict=True))
            r['blank'] = out.count(None)
        print(name,sum(r['hits'] for r in panel),sum(r['blank'] for r in panel),
              sum(len(r['labels']) for r in panel),sum(r['work'] or 0 for r in panel),
              [(i,r['forked_at'],r['hits']) for i,r in enumerate(panel) if r['origin']])
    return report


if __name__=='__main__':
    check()
    one = evaluate((s.TEACH,s.CHECK,s.TEST),{k:s.read(k) for k in s.SOURCES},
                   lambda i,x:s.exam.label(s.TASKS[i],x),8)
    two = evaluate(challenge.split(),trial.read_hosts(),trial.truth,4)
    raw = g.encode([one,two])+b'\n'
    path = ROOT/'specialize.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
