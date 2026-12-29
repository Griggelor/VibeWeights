"""Recompute paired effects, displacements, first-gap success and exact switch counts."""
from collections import defaultdict
import json
from pathlib import Path

HERE = Path(__file__).parent
WORDS = ('wartung','betrieb','diagnose','einsatz')


def read(file):
    return json.loads((HERE/file).read_bytes())


def paired(rows,arms,hero,comparators,stage=1):
    score = {}
    for j,key in enumerate(arms):
        values = [r[-1][2*j+stage if stage is not None else j] for r in rows]
        score[key] = [int(x[6:],16) for x in values]
    for key in comparators:
        values = defaultdict(int)
        lost = 0
        for r,v,k in zip(rows,score[hero],score[key],strict=True):
            values[r[0]] += v.bit_count()-k.bit_count()
            lost += (k&~v).bit_count()
        diff = list(values.values())
        print(hero,key,sum(diff),sum(x>0 for x in diff),sum(x<0 for x in diff),
              sum(sorted(diff)[:-2]),lost)


def table(rows,arms,stage=1,*,gap=False):
    a,b,c = [],[],[]
    for j,key in enumerate(arms):
        values = [r[-1][2*j+stage if stage is not None else j] for r in rows]
        a.append(sum(int(x[:6],16).bit_count() for x in values))
        b.append(sum(int(x[6:],16).bit_count() for x in values))
        if gap:
            c.append(sum(((int(v[:6],16)>>(6*r[2]))&63).bit_count() for r,v in zip(rows,values)))
    print('single',*a,'triple',*b,'gap',*c)


def changes(rows,arms,offset):
    switched = [sum(k is not None and w in r[offset] for r in rows
                    for k,w in zip(r[t],WORDS,strict=True)) for t in range(offset+1,len(rows[0])-1)]
    false = [sum(k is not None and w not in r[offset] for r in rows
                 for k,w in zip(r[t],WORDS,strict=True)) for t in range(offset+1,len(rows[0])-1)]
    print('changed detected',*switched,'unchanged restarted',*false)
    for selected in (True,False):
        hits = [sum(((int(r[-1][j][:6],16)>>(6*i))&63).bit_count()
                    for r in rows for i,w in enumerate(WORDS) if (w in r[offset])==selected)
                for j in range(len(arms))]
        print('single changed' if selected else 'single stable',*hits)


def show():
    d = read('transfer11gz.json')
    print('HH purchases in teaching',sum(x[1] for x in d['teaching']))
    for block,arm_key in (('primary','arms'),('change','drift'),('second','relay')):
        arms = d[arm_key]
        print(block,*arms)
        source = d[block]['rows']
        for world in dict.fromkeys(r[1] for r in source):
            rows = [r for r in source if r[1]==world]
            print(world)
            if block=='change':
                table(rows,arms,None)
                paired(rows,arms,'adaptive',arms[:-1],None)
                changes(rows,arms,5)
            else:
                table(rows,arms,0)
                table(rows,arms,gap=block=='primary')
                if block=='primary':
                    print('full purchase learned and fixed',sum(r[4] for r in rows),sum(r[5] for r in rows))
                    paired(rows,arms,'belief',arms[1:6])
                    paired(rows,arms,'active',('first','margin'))
                    paired(rows,arms,'chosen',('complete','stop','rule','active'))
                else:
                    paired(rows,arms,'relay',('private','direct','echo'))
                    paired(rows,arms,'without_b',('remove_relay',))
        if block=='primary':
            print('all worlds grouped by seed')
            paired(source,arms,'chosen',('complete','stop','rule','active'))
    d = read('shift11hl.json')
    for block in ('before','after'):
        arms = d['first' if block=='before' else 'second']
        print(block,*arms)
        source = d[block]['rows']
        for world in dict.fromkeys(tuple(r[1:2 if block=='before' else 3]) for r in source):
            rows = [r for r in source if tuple(r[1:1+len(world)])==world]
            print(*world)
            table(rows,arms,None)
            if block=='before':
                paired(rows,arms,'belief',arms[:5],None)
                paired(rows,arms,'expanded',arms[:6],None)
            else:
                changes(rows,arms,4)
                paired(rows,arms,'adaptive',arms[:3],None)
                paired(rows,arms,'adaptive_plus',arms[4:7],None)


if __name__=='__main__':
    show()
