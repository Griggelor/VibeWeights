"""Paired KJ analysis. Policy key kg inside KJ denotes the original loss rule."""
from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
new = json.loads((here/'kj.json').read_bytes())
original = (here/'kg.json').read_bytes()
if sha256(original).hexdigest() != new['kg']:
    raise ValueError('different KG record')
old = json.loads(original)
rows = list(zip(old['schools'], new['schools'], strict=True))
modes = ('half', 'tenth', 'none')
for names in [(k,) for k in modes]+[modes]:
    cases = [(a['cases'][mode], b['cases'][mode]) for a,b in rows for mode in names]
    changed = [(a,b) for a,b in cases if a['selected']['kg'] != b['selected']['kg']]
    delta = [b['scores']['kg'][0]-a['scores']['kg'][0] for a,b in changed]
    print('+'.join(names), 'changed, W/L/=', len(changed), sum(x>0 for x in delta),
          sum(x<0 for x in delta), delta.count(0), 'active',
          sum(any(b['selected']['kg']) for a,b in cases))
    for title, index, key in [('KJ',1,'kg'), ('KG',0,'kg'),
                              *((k,0,k) for k in ('own','quarter','half','kd','kd2','halfsplit')),
                              *((k,1,k) for k in ('raw','same','early','separate','kg2','kg4'))]:
        scores = [case[index]['scores'][key] for case in cases]
        hits, gain, loss, _, used, right = [sum(col) for col in zip(*[x[:6] for x in scores],strict=True)]
        diff = [b['scores']['kg'][0]-score[0] for (_,b),score in zip(cases,scores,strict=True)]
        width = 2*len(names)
        gaps = [sum(diff[k:k+width]) for k in range(0,len(diff),width)]
        print(f'{title:10}', hits, gain, loss, used, right, 'net', *(gain-p*loss for p in (1,2,4)),
              gaps, sum(d>0 for d in gaps),sum(d<0 for d in gaps),sum(sorted(gaps)[:-2]))
