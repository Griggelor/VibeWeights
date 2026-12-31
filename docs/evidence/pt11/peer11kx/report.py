"""Paired group contrasts, exposure and distinct-question counts. No NumPy needed."""
from collections import Counter
import json
from pathlib import Path
import sys

NAMES = ('social','age_social','swapped','pure','kr','age',
         'own','quarter','half','kd','mutual','full','single','project')


def stats(record, price, after=False):
    offset = {1:0, 4:14}[price]
    groups = {'vw-peers-1':9, 'vw-peers-dev-1':4}[record['schema']]
    layout = [(f,s,t) for f in range(groups) for s in range(4) for t in range(4)]
    if (len(record['rows']) != 3*len(layout) or len(record['overlap']) != len(layout)
            or record['published'] != 0):
        raise ValueError('incomplete archive')
    out = {}
    for j,key in enumerate(NAMES,offset):
        total = Counter()
        by_group = [0]*groups
        multi = [0]*6
        for pos, (f,s,t) in enumerate(layout):
            rows = record['rows'][3*pos:3*pos+3]
            same = record['overlap'][pos]
            if (any((r['f'],r['s'],r['t']) != (f,s,t) for r in [same,*rows])
                    or [r['mode'] for r in rows] != ['all','half','none']
                    or len({r['own'] for r in rows}) != 1):
                raise ValueError('different local reference')
            if after and not s:
                continue
            counts = same['counts'][j]
            cases = [r['effects'][r['picks'][j]] for r in rows]
            for i in range(2):
                block = counts[3*i:3*i+3]
                if (sum(v[i] for v in cases) != sum(n*x for n,x in enumerate(block,1)) or
                        sum(block) > (rows[0]['own'] if i else 16-rows[0]['own'])):
                    raise ValueError('overlap differs from paired effects')
            multi = [x+y for x,y in zip(multi, counts, strict=True)]
            for r,(repair,harm) in zip(rows,cases,strict=True):
                value = repair-price*harm
                by_group[f] += value
                total[r['mode']] += value
                total['school'+str(s)] += value
                total['lesson'+str(t)] += value
                total.update(hits=r['own']+repair-harm, repairs=repair, harms=harm,
                             score=value, decisions=int(r['picks'][j]!=r['picks'][offset+4]),
                             active=int(r['heads'][r['picks'][j]] != r['heads'][0]))
        if key == 'social':
            main = by_group
        difference = [x-y for x,y in zip(main,by_group,strict=True)]
        out[key] = dict(total=total, multiplicity=multi, groups=by_group,
                        delta=sum(difference), wins=sum(v>0 for v in difference),
                        losses=sum(v<0 for v in difference), rest=sum(sorted(difference)[:-2]))
    return out


if __name__ == '__main__':
    for name in sys.argv[1:]:
        data = json.loads(Path(name).read_bytes())
        for price in (1,4):
            for after in (False,True):
                results = stats(data,price,after)
                print(name, price, 'after cold' if after else 'all')
                print('method hits repairs harms net distinct_R distinct_H all half none diff W L rest')
                for k,r in results.items():
                    v,m = r['total'],r['multiplicity']
                    print(k, v['hits'],v['repairs'],v['harms'],v['score'],sum(m[:3]),sum(m[3:]),
                          v['all'],v['half'],v['none'],r['delta'],r['wins'],r['losses'],r['rest'])
