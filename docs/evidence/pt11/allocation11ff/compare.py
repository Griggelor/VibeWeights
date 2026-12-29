"""Recompute the FF2 contrasts and FG witness effects from the archived rows."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def allocation(rows):
    for index,cost in enumerate((2,4,8)):
        print('price',cost,Counter(r['selection'][index] for r in rows))

        def selected(r,k):
            return r['scores'][r['selection'][index] if k=='learned' else k]

        for column in (3,5):
            def net(r,k):
                s = selected(r,k)
                return s[column]-cost*s[column+1]

            print('usual' if column==3 else 'changed')
            for k in ('fe','split','joint','matched','learned'):
                print(k, round(mean(net(r,k) for r in rows),6),
                      [sum(selected(r,k)[j] for r in rows) for j in (0,1,2,column,column+1)])
            print('upper bound',round(mean(max(net(r,'split'),net(r,'joint')) for r in rows),6))
            for k,other in (('learned','joint'),('learned','split'),('joint','fe'),
                            ('joint','split'),('matched','split')):
                totals = Counter()
                for r in rows:
                    totals[r['seed']] += net(r,k)-net(r,other)
                order = sorted(totals,key=lambda s:(totals[s],s))
                keep = set(order[:-2])
                diff = [net(r,k)-net(r,other) for r in rows if r['seed'] in keep]
                print(k,other,sum(t>0 for t in totals.values()),sum(t==0 for t in totals.values()),
                      sum(t<0 for t in totals.values()),sum(totals.values()),
                      'removed',order[-2:],'remaining',round(mean(diff),6))
            if cost==4 and column==3:
                for same in (True,False):
                    sub = [r for r in rows if (selected(r,'joint')[0]==selected(r,'split')[0])==same]
                    print('same cost',same,len(sub),sum(net(r,'joint')-net(r,'split') for r in sub))
    print('price-sensitive plans',sum(len(set(r['selection']))>1 for r in rows))


def evidence(data):
    wrong,right = data['prior']
    for votes in product((0,1),repeat=len(data['sources'])):
        odds = (right+1)/(wrong+1)
        for vote,(_,counts) in zip(votes,data['sources'],strict=True):
            odds *= (counts[2+vote]+1)/(sum(counts[2:])+2)
            odds /= (counts[vote]+1)/(sum(counts[:2])+2)
        print('votes',votes,'odds',round(odds,6),'hold',odds<4)
    for key in ('profile','group'):
        for name in sorted({r[key] for r in data['rows']}):
            rows = [r for r in data['rows'] if r[key]==name]
            print(name,sum(r['cases'] for r in rows),sum(r['changed'] for r in rows))
            for phase in ('closed','first','together','second','released'):
                print(phase, {k:[sum(r['scores'][phase][k][i] for r in rows) for i in range(3)]
                              for k in ('continue','simple','learned')})


if __name__=='__main__':
    allocation(json.loads((HERE/'strategy11ff2.json').read_bytes())['rows'])
    evidence(json.loads((HERE/'reopen11fg.json').read_bytes()))
