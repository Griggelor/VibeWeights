"""Collect the complete per-job plain text logs, keeping individual event records."""
from pathlib import Path
from collections import defaultdict
import json
import re
import sys


def collect(folder,dest,stage):
    rows = defaultdict(list)
    for path in folder.glob('*.txt'):
        for line in path.read_text().splitlines():
            match = re.search(r'PT11AP ([A-Z]+) (\{.*\})$',line.strip())
            if match:
                rows[match[1]].append(json.loads(match[2]))
    dest.mkdir(exist_ok=True,parents=True)

    def save(name,data):
        path = dest/(name+'.json')
        with path.open('x') as out:
            out.write('[\n'+',\n'.join('  '+json.dumps(v,allow_nan=False,sort_keys=True,
                      separators=(',',':')) for v in data)+'\n]\n')
    seeds = [16521,16522,17521,17522]
    if stage=='discovery':
        for seed in seeds:
            events = sorted((r for v in rows['EVENTS'] if v['seed']==seed for r in v['rows']),
                            key=lambda r:r['t'])
            if [r['t'] for r in events]!=list(range(720)):
                raise ValueError('incomplete event log')
            save('events'+str(seed),events)
        names = ('LIFE','CORE')
    elif stage=='isolate':
        names = ('ISOLATE',)
    elif stage=='confirm':
        names = ('CONFIRM','CONTROL','TRAJECTORY','TRANSFER')
    else:
        raise ValueError('unknown stage')
    for key in names:
        ordered = sorted(rows[key],key=lambda v:(v['seed'],v.get('name',''),v.get('key','')))
        if sorted(set(v['seed'] for v in ordered))!=seeds:
            raise ValueError('missing rows for '+key)
        if len(set((v['seed'],v.get('name'),v.get('key')) for v in ordered))!=len(ordered):
            raise ValueError('duplicate results')
        save(key.lower(),ordered)


if __name__=='__main__':
    collect(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])

