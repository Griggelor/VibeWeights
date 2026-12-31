"""Paired schools and sensitivity to the cost of each new error."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy
import sys

KT = runpy.run_path(str(Path(__file__).with_name('choice_kt.py')))
KS = KT['KS']


def report(folder):
    data = json.loads((folder/'kt.json').read_bytes())
    obs = KS['read'](folder)
    if (data['schema']!='vw-bandit-1' or type(data['published']) is not int or data['published']!=0
            or data['ks']!=sha256((folder/'ks.json').read_bytes()).hexdigest()):
        raise ValueError('incompatible KT inputs')
    controls = tuple('fixed_'+k for k in KS['METHODS'])+('geometry','age','blind')
    if set(controls).intersection(KT['VARIANTS']) or len(set(controls))!=len(controls):
        raise ValueError('control name overlaps a policy')
    order = product(KS['SCHOOLS'],KS['MODES'],(0,2),KT['VARIANTS'])
    summary = {}
    for key,entry in zip(order,data['runs'],strict=True):
        if tuple(entry[k] for k in ('seed','mode','lag','variant'))!=key:
            raise ValueError('KT schedule')
        summary[key] = entry['totals']
    for lag in (0,2):
        print('lag',lag,'n 15360 correct repairs harms net net4 extra | learned minus method W L rest')
        stats = Counter()
        for seed,mode in product(KS['SCHOOLS'],KS['MODES']):
            rows = KS['stream'](obs,seed,mode)
            for k in (*KT['VARIANTS'],*controls):
                if k in controls:
                    j = controls.index(k)
                    rowsums = [x['effects'][j if j<8 else x['picks'][j-8]] for x in rows]
                    r,h = (sum(column) for column in zip(*rowsums,strict=True))
                    total = (sum(x['own'] for x in rows)+r-h,r,h,0)
                else:
                    total = [v/32 for v in summary[seed,mode,lag,k]]
                hits,r,h,checks = total
                expected = 16*sum(len({r['picks'][0],r['picks'][2],0})-1 for r in rows) if k=='full' else 0
                if checks!=expected or hits != sum(x['own'] for x in rows)+r-h:
                    raise ValueError('inconsistent KT accounting')
                stats[k,seed] += r-h
                stats[k,mode] += r-h
                for i,v in enumerate(total):
                    stats[k,i] += v
        for k in (*KT['VARIANTS'],*controls):
            d = [stats['learned',s]-stats[k,s] for s in KS['SCHOOLS']]
            ok,r,h,c = [stats[k,j] for j in range(4)]
            if ok-r+h!=stats['fixed_own',0]:
                raise ArithmeticError('duplicated reference or missing checks')
            print(k,ok,r,h,r-h,r-4*h,c,'|',sum(d),sum(x>0 for x in d),sum(x<0 for x in d),
                  sum(sorted(d)[:-2]))
            if k in KT['VARIANTS']:
                print(' by offer',[stats[k,m] for m in KS['MODES']])


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
