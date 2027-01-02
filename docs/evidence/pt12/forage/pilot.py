"""Exploratory forward replay. Every access passes through the counted callback."""
from collections import Counter
import json
from pathlib import Path
import sys
import exam
import study as s
import transfer
from vibeweights import forage12 as f

ROOT = Path(__file__).resolve().parent


def run(hosts):
    cases = {}
    routes = {}
    for task in s.TASKS:
        for n in (0,4,8,12):
            own = f.add({},exam.SEED[task][:n])
            checks = exam.AUDIT[task]
            for k,host in hosts.items():
                key = f'{task}/{n}/{k}'
                seen = set()
                def ask(x):
                    if x in seen or x not in s.POOLS[task]:
                        raise ValueError('unauthorized read')
                    seen.add(x)
                    return host[task,x]
                chosen,route = f.investigate(own,checks,s.POOLS[task],ask)
                if route['calls']!=len(seen):
                    raise ValueError('unaccounted query')
                routes[key] = route
                cases[key] = dict(own=own,trial=chosen,local=f.add(own,checks),rehearsal=own,choice={})
    predictions = transfer.cold(cases)
    all_rows = {}
    for key,out in predictions.items():
        t = key.split('/')[0]
        def hits(k):
            return {i for i,(p,(_,y)) in enumerate(zip(out[k],exam.TEST[t],strict=True)) if p==y}
        a,b = hits('own'),hits('trial')
        all_rows[key] = dict(**routes[key],right=len(b),gain=len(b-a),loss=len(a-b))
    for n in ('0','4','8','12',None):
        rows = [r for k,r in all_rows.items() if n is None or k.split('/')[1]==n]
        print(n,Counter((r['calls'],r['accepted']) for r in rows),
              {v:sum(r[v] for r in rows) for v in ('calls','right','gain','loss')})
    return all_rows


if __name__=='__main__':
    data = f.encode(run(s.source()))+b'\n'
    path = ROOT/'pilot.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('changed results')
