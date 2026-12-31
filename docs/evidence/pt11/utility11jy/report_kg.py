"""Paired KG analysis with the predeclared multi-condition endpoint."""
import json
from pathlib import Path


def report(schools, names, candidate='kg'):
    keys = ('own', 'quarter', 'half', 'kd', 'kd2', 'halfsplit', 'oracle',
            'separate', 'early', 'raw', 'same', 'kg', 'kg2', 'kg4')
    cases = [s['cases'][name] for s in schools for name in names]
    print('+'.join(names), 'after B removed',sum(c['first'][0] for c in cases), 'after A removed', sum(c['single'][0] for c in cases))
    print('arm   hits gain loss ties used right possible .25 .5 1 2    net1 net2 net4    candidate minus arm   W/L/rest')
    for arm in keys:
        rows = [c['scores'][arm] for c in cases]
        totals = [sum(col) for col in zip(*(row[:-1] for row in rows), strict=True)]
        gain, loss = totals[1:3]
        diff = [case['scores'][candidate][0]-row[0] for case, row in zip(cases, rows, strict=True)]
        size = len(names)*2
        gaps = [sum(diff[k:k+size]) for k in range(0, len(diff), size)]
        print(f'{arm:10}', *totals, ' ', *(gain-k*loss for k in (1, 2, 4)), gaps,
              sum(d>0 for d in gaps),sum(d<0 for d in gaps),sum(sorted(gaps)[:-2]))


    for mode in ('kg','kg2','kg4','raw','same','early','separate'):
        decisions = [case['selected'][mode] for case in cases]
        changed = [(c,p) for c,p in zip(cases, decisions, strict=True) if any(p)]
        training = [c['effects'][5*p[0]+p[1]] for c,p in changed]
        net = [c['scores'][mode][0]-c['scores']['own'][0] for c,_ in changed]
        print('usage', mode, len(changed), 'both', sum(all(p) for p in decisions),
              'routes', [sum(p.count(i) for p in decisions) for i in range(5)],
              'lesson delta', sum(g-l for g,l,_,_ in training),
              'final W/L/=', sum(t>0 for t in net), sum(t<0 for t in net), net.count(0))


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('kg.json').read_bytes())
    for name in ('all','half','tenth','one','solo','none','far'):
        report(data['schools'], (name,))
    report(data['schools'], ('half', 'tenth', 'none'))
