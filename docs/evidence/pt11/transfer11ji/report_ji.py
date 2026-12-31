"""Paired image, purchase and retention summaries. Counts are by school."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def differences(a,b):
    d = sorted(x-y for x,y in zip(a,b,strict=True))
    return sum(d),sum(v>0 for v in d),sum(v<0 for v in d),sum(d[:-2])


def report(file):
    doc = json.loads(file.read_bytes())
    schools = doc['schools']
    print(file.name, len(schools)*doc['size'], 'arms', *doc['arms'])
    def outcomes(panel,arm='acquired',item=0):
        k = doc['arms'].index(arm)
        return [s['panels'][panel]['marks'][k][item] for s in schools]
    for p in schools[0]['panels']:
        print(p, *(sum(outcomes(p,a)) for a in doc['arms']))
    if 'orders' not in schools[0]:
        for other in doc['arms'][1:]:
            print('mixed',other,*differences(outcomes('mixed'),outcomes('mixed',other)),
                  'rare',sum(outcomes('mixed',other,10)))
        def total(arm):
            return [a+b for a,b in zip(outcomes('t13',arm),outcomes('t21',arm),strict=True)]
        print('time',*differences(total('acquired'),total('frozen')))
        print('rare',sum(outcomes('mixed',item=10)))
    else:
        for way in schools[0]['orders']:
            print(way,'purchases of rare',sum(s['orders'][way].count(s['rare']) for s in schools))
            for stage in range(3):
                p,q = f'need-{stage}', f'{way}-{stage}'
                print(q,sum(outcomes(q,item=10)), 'rare',*differences(outcomes(p,item=10),outcomes(q,item=10)),
                      'total',*differences(outcomes(p),outcomes(q)))
        print('veto',sum(s['panels']['need-0']['veto'] for s in schools),
              'rare', *(sum(outcomes('need-0',a,10)) for a in doc['arms']))


if __name__=='__main__':
    for name in ('ji','jj'):
        for suffix in ('','_fashion','_kmnist'):
            report(HERE/(name+suffix+'.json'))
