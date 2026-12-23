"""Collect the five full job logs into a new evidence directory."""
import json
from pathlib import Path
import re
import sys
from collections import defaultdict


def collect(folder,dest):
    groups = defaultdict(list)
    for f in folder.glob('*.txt'):
        for line in f.read_text().splitlines():
            match = re.search(r'PT11AQ ([A-Z]+) (\{.*\})$',line.strip())
            if match:
                groups[match[1]].append(json.loads(match[2]))
    names = dict(RUN=8,SCORE=None,VALUE=20,TRIAL=16,MISSED=4,GUARD=4,CORE=4)
    if set(groups)!=set(names):
        raise ValueError('missing or extra record type')
    def key(r):
        return r['seed'],r.get('media'),r.get('group'),r.get('name'),r.get('block')
    for tag,n in names.items():
        rows = groups[tag]
        if (n and len(rows)!=n) or len({key(v) for v in rows})!=len(rows):
            raise ValueError('wrong or duplicate rows '+tag)
    dest.mkdir(exist_ok=False,parents=True)
    for tag,rows in groups.items():
        raw = '[\n'+',\n'.join('  '+json.dumps(v,allow_nan=False,sort_keys=True,
            separators=(',',':')) for v in sorted(rows,key=key))+'\n]\n'
        (dest/(tag.lower()+'.json')).write_text(raw)


if __name__=='__main__':
    collect(Path(sys.argv[1]),Path(sys.argv[2]))

