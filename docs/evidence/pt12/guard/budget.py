"""Exploratory paired budgets, unseen orders, frozen whole Qwen replies."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys

import transfer as t
from vibeweights import guard12 as g, reason12 as r


def run():
    models, records = {}, []
    pairs = list(t.fresh.new_pairs())
    hosts = {h:t.e.read(h) for h in t.e.HOSTS}
    for op in 'AB':
        def check(a,b,y):
            if (a,b) in pairs:
                raise ValueError('exam used for training')
            return str(int(a)*(1 if op=='A' else 3)+int(b))==y
        for size in (8,16,32,96):
            for host,data in hosts.items():
                direct = [(*q,y) for q,y,_ in data[op]['whole']]
                for seed in range(12060,12065):
                    rows = Random(seed).sample(direct,96)[:size]
                    for arm in ('fixed','active','focused','no_prior'):
                        trial = g.compose(rows,check,review=check,seed=seed,
                            active=arm!='fixed',focused=arm in ('focused','no_prior'),
                            prior=arm!='no_prior')
                        model = trial['cell']
                        if model:
                            models[r.fingerprint(model)] = model
                        records.append(dict(op=op,size=size,host=host,seed=seed,arm=arm,
                            status=trial['status'],cell=model,questions=len(trial['trace']),
                            checks=len(trial['checks']),compared=trial['compared']))
    answers = dict(zip(models,t.detached(list(models.values()),pairs),strict=True))
    totals = {}
    for rec in records:
        out = answers.get(r.fingerprint(rec['cell']),[])
        correct = sum((1 if rec['op']=='A' else 3)*int(a)+int(b)==int(y)
                      for (a,b),y in zip(pairs,out,strict=True)) if out else 0
        rec['right'] = correct
        group = rec['op'], rec['size'], rec['arm']
        totals.setdefault(group,Counter()).update(dict(passed=int(correct==192),
            errors=int(bool(out) and correct!=192),asks=rec['questions'],checks=rec['checks'],
            compared=rec['compared']))
    for k,v in totals.items():
        print(*k, *[v[key] for key in ('passed','errors','asks','checks','compared')],flush=True)
    return records


if __name__=='__main__':
    data = r.encode(run())+b'\n'
    path = Path(__file__).with_name('budget.json')
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('budget replay mismatch')
