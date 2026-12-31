"""Aggregate JY without mistaking two complementary sides for independent schools."""
from pathlib import Path
import json

doc = json.loads(Path(__file__).with_name('jy.json').read_bytes())
schools = doc['schools']
for phase in (0, 1):
    for name in ('all', 'half', 'tenth', 'one', 'solo', 'none', 'far'):
        cases = [s['phases'][phase]['cases'][name] for s in schools]
        print(phase, name, 'observed', sum(sum(c['observed']) for c in cases),
              'after removal', sum(c['single'][0] for c in cases))
        print('arm   hits gain loss ties used right possible .25 .5 1 2    net1 net2 net4     jy minus arm   W/L/rest')
        for arm in ('own','quarter','half','ju','double','split','mutual','fifth','oracle',
                    'single','group','jy','jy2','jy4'):
            rows = [c['scores'][arm] for c in cases]
            totals = [sum(col) for col in zip(*(row[:-1] for row in rows), strict=True)]
            gain, loss = totals[1:3]
            diff = [case['scores']['jy'][0]-row[0] for case, row in zip(cases, rows, strict=True)]
            gaps = [sum(diff[k:k+2]) for k in range(0, len(diff), 2)]
            print(f'{arm:7}', *totals, ' ', *(gain-k*loss for k in (1, 2, 4)), gaps,
                  sum(d>0 for d in gaps),sum(d<0 for d in gaps),sum(sorted(gaps)[:-2]))
