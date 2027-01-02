"""Read-only inventory of earlier four-host traces. No labels or new host calls."""
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent/'evidence'/'pt12'/'growth'
sys.path.insert(0,str(ROOT))
import questions
import challenge


def check(course,folder):
    rows = course.questions()
    data,control,exam = map(set,course.split())
    if (len(data)!=24 or len(control)!=8 or len(exam)!=32 or len(data|control|exam)!=64
            or len(rows)!=len(course.RULES)*24 or len(set((k,x) for k,x,_ in rows))!=len(rows)
            or any({x for _,x,_ in rows[i:i+24]}!=data or len({k for k,_,_ in rows[i:i+24]})!=1
                   for i in range(0,len(rows),24))):
        raise ValueError('split mismatch')
    hashes = json.loads((folder/'captures.json').read_bytes())
    if set(hashes)!={'qwen','phi','granite','gemma'}:
        raise ValueError('host mismatch')
    votes = {}
    for name,digest in sorted(hashes.items()):
        raw = (folder/(name+'.json')).read_bytes().replace(b'\r\n',b'\n')
        host = json.loads(raw)
        if (sha256(raw).hexdigest()!=digest or host['name']!=name
                or host['questions']!=course.signature() or len(host['deltas'])!=len(rows)
                or any(type(v) not in (int,float) or not isfinite(v) or v==0 for v in host['deltas'])):
            raise ValueError('bad trace')
        projections = host.get('projections') or []
        if len(projections)!=(0 if name=='gemma' else len(rows)):
            raise ValueError('missing channel')
        votes[name] = [v>0 for v in host['deltas']]
        fixed = sum(len(set(votes[name][i:i+24]))==1 for i in range(0,len(rows),24))
        print(name,'B votes',sum(votes[name]),'constant tasks',fixed)
    counts = [0]*3
    for column in zip(*votes.values(),strict=True):
        counts[min(sum(column),4-sum(column))] += 1
    print(course.__name__,len(rows),'unanimous/3:1/2:2',counts)
    for left,right in combinations(votes,2):
        print(left,right,sum(x!=y for x,y in zip(votes[left],votes[right],strict=True)))


if __name__=='__main__':
    check(questions,ROOT)
    check(challenge,ROOT/'challenge')
