"""Show school differences and alternative damage costs from the verified JX file."""
import json
from pathlib import Path

record = json.loads(Path(__file__).with_name('jx.json').read_bytes())
schools = record['schools']
print(len(schools), 'schools using the same', record['size'], 'requests. Missing', record['missing'])
for mode in ('all','half','tenth','one','alien','solo'):
    cases = [s['cases'][mode] for s in schools]
    print(mode, 'split after one removal', sum(c['single']['hits'] for c in cases))
    print('rule       hits gain loss used right available net1 net2 net4   split minus rule')
    for key in ('own','learned','quarter','adaptive','joint','split','mutual','oracle'):
        rows = [c['scores'][key] for c in cases]
        hits,gain,loss,used,right,possible = [
            sum(r[k] for r in rows) for k in ('hits','gain','loss','used','right','possible')]
        gaps = [c['scores']['split']['hits']-c['scores'][key]['hits'] for c in cases]
        print(f'{key:<9} {hits:5} {gain:4} {loss:4} {used:4} {right:5} {possible:9}',
              *(f'{gain-i*loss:4}' for i in (1,2,4)), gaps)
