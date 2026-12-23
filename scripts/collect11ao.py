"""Extract a full set of PT11AO job logs into a new directory."""
from collections import defaultdict
from pathlib import Path
import json
import re
import sys


def gather(folder):
    rows = defaultdict(list)
    for f in folder.glob('*.txt'):
        for line in f.read_text().splitlines():
            match = re.search(r'PT11AO ([A-Z]+) (\{.*\})$',line.strip())
            if match:
                rows[match[1]].append(json.loads(match[2]))
    return rows


def save(name,value):
    raw = '[\n'+',\n'.join('  '+json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False) for v in value)+'\n]' if isinstance(value,list) else json.dumps(value,sort_keys=True,allow_nan=False,indent=2)
    (dest/(name+'.json')).write_text(raw+'\n')


def fetch(kind,expected):
    rows = records
    for k,n in expected.items():
        assert len(rows[k])==n,(k,len(rows[k]))
        save(k.lower(),sorted(rows[k],key=lambda v:tuple(v.get(p,'') for p in
            ('seed','kind','mode','t','time','age','rep','donor'))))
    return rows

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    folder,dest = map(Path,sys.argv[1:])
    records = gather(folder)
    dest.mkdir(parents=True,exist_ok=False)
    for kind in ('past','locate','course','cross','cal','repeat'):
        if kind=='past':fetch(kind,{'PAST':24})
        elif kind=='locate':fetch(kind,{'LAYERS':12,'READERS':48,'REPLAY':8})
        elif kind=='course':
            rows=fetch(kind,{'CORE':4,'RESTART':4,'RESULT':20,'SKILL':60,'DREAM':4})
            for seed in [16521,16522,17521,17522]:
                parts=sorted((r for r in rows['POLICY'] if r['seed']==seed),key=lambda v:v['offset'])
                policy=''
                for part in parts:
                    assert len(policy)==part['offset']
                    policy+=part['part']
                save('policy'+str(seed),json.loads(policy))
                trace=sorted((v for r in rows['EVENTS'] if r['seed']==seed for v in r['rows']),
                             key=lambda r:r['t'])
                assert [v['t'] for v in trace]==list(range(288))
                save('events'+str(seed),trace)
        elif kind=='cross':fetch(kind,{'CROSS':96})
        elif kind=='cal':fetch(kind,{'CAL':72})
        elif kind=='repeat':fetch(kind,{'REPEAT':112})
