"""Paired KD analysis with the predeclared multi-condition endpoint."""
import json
from pathlib import Path


def report(schools, phase, names, candidate='kd'):
    keys = ('own', 'quarter', 'half', 'ju', 'double', 'split', 'halfsplit', 'jy',
            'oracle', 'constant', 'linear', 'kd', 'kd2', 'kd4')
    cases = [s['phases'][phase]['cases'][name] for s in schools for name in names]
    print(phase, '+'.join(names), 'after A removed', sum(c['single'][0] for c in cases))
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


if __name__ == '__main__':
    data = json.loads(Path(__file__).with_name('kd.json').read_bytes())
    for i, labels in enumerate((('half','none'), ('all','half','tenth','one','solo','none','far'))):
        for label in labels:
            report(data['schools'], i, (label,))
    report(data['schools'], 1, ('half', 'tenth', 'none'))
