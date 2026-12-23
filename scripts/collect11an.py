"""Extract a complete PT11AN run into a new directory, without replacing evidence."""
import sys
import re
import json
from pathlib import Path
from collections import defaultdict


def collect(folder,dest):
    rows = defaultdict(list)
    for f in folder.glob('*.txt'):
        for line in f.read_text().splitlines():
            match = re.search(r'PT11AN ([A-Z]+) (\{.*\})$',line.strip())
            if match:
                rows[match[1]].append(json.loads(match[2]))
    dest.mkdir(parents=True,exist_ok=False)
    def save(name,raw):
        if isinstance(raw,list):
            body = '[\n'+',\n'.join('  '+json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False) for v in raw)+'\n]'
        else:
            body = json.dumps(raw,indent=2,sort_keys=True,allow_nan=False)
        (dest/(name+'.json')).write_text(body+'\n')
    for k,n in [('RESULT',56),('CORE',4),('PROOF',4),('EXPANSION',4),('FIXED',12),('EXAM',16),('STABLE',68),('AGE',16)]:
        v = rows[k]
        assert len(v)==n,(k,len(v))
        save(k.lower(),sorted(v,key=lambda a:(a['root'],a.get('seed'),a.get('mode'),a.get('start'))))
    assert len(rows['SOURCES'])==1
    save('sources',rows['SOURCES'][0])
    for root in (16521,16522,17521,17522):
        parts = sorted([v for v in rows['METHOD'] if v['root']==root],key=lambda v:v['offset'])
        method = ''
        for v in parts:
            assert v['offset']==len(method)
            method += v['part']
        save('method'+str(root),json.loads(method))
    for seed in [16521,16522,17521,17522,*range(31000,31008)]:
        events = [v for a in rows['EVENTS'] if a['seed']==seed for v in a['rows']]
        assert len(events)==(144 if seed<31000 else 96)
        save('events'+str(seed),sorted(events,key=lambda v:v['t']))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
