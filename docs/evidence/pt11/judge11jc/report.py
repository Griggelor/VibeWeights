"""School-paired totals. Rerunning on the same images does not create independent tests."""
from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def report(key):
    data = json.loads((HERE/(key+'.json')).read_bytes())
    study = key[:2]
    arms = data['arms']
    print(key,arms)
    groups=defaultdict(list)
    for row in data['rows']:
        groups[(row[0]//8 if study=='jc' else 0,row[1])].append(row)
    for (_,mode),rows in groups.items():
        scores = [row[3 if study=='jh' else 4] for row in rows]
        if len(set(r[0] for r in rows))!=8 or len(rows)!=8:
            raise ValueError('incomplete schools')
        by_arm = list(zip(*scores,strict=True))
        def totals(i):
            return [sum(r[i] for r in a) for a in by_arm]
        def compare(i,j):
            return sum(r[i][0]>r[j][0] for r in scores)
        print('condition',rows[0][0],mode,'of',data['size']*len(rows))
        print('right',totals(0))
        print('ties',totals(1))
        print('won/lost',[(compare(0,k),compare(k,0)) for k in range(len(arms))])
        matrix = 2 if study=='jh' else 4
        print('errors main',[sum(sum(r[matrix][k])-r[matrix][k][k] for r in by_arm[0]) for k in range(10)])
        if study=='jh':
            print('bytes min/max',[(min(r[4] for r in a),max(r[4] for r in a)) for a in by_arm])
            print('total bytes',totals(4))
            print('smaller',sum(r[0][4]<r[1][4] for r in scores))
        else:
            for i,title in ((2,'pairs'),(3,'kept'),(6,'reversed ties'),(7,'gained'),(8,'lost'),(9,'zero')):
                print(title,totals(i))
            if study=='jd':
                if mode=='mixed':
                    for k,name in enumerate(arms[1:],1):
                        gaps = [r[0][0]-r[k][0] for r in scores]
                        print('against',name,'deltas',gaps,'without two best',sum(sorted(gaps)[:-2]))
                shares = [p for r in rows for p in r[5]]
                print('rare',totals(10))
                print('fraction mean, zero, full',sum(shares)/len(shares),shares.count(0),shares.count(1000))
            else:
                print('learn vs empirical plus',compare(0,7),compare(7,0))


if __name__=='__main__':
    for name in sys.argv[1:] or ('jc','jc_mnist','jd','jd_mnist','jh','jh_mnist'):
        report(name)
