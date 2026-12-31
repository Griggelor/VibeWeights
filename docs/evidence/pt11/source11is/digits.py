"""Summarize paired schools without treating repeated images as new examples."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent


def report(key):
    d=json.loads((HERE/(key+'.json')).read_bytes())
    print(key,d['arms'])
    for n in sorted({row[1] for row in d['rows']}):
        by_arm=list(zip(*(r[5] for r in d['rows'] if r[1]==n),strict=True))
        print('condition',n,'of',len(by_arm[0])*d['size'])
        print('right',[sum(r[0] for r in a) for a in by_arm])
        print('ties',[sum(r[1] for r in a) for a in by_arm])
        print('kept',[sum(r[3] for r in a) for a in by_arm])
        for arm in (['learn','no_local'] if 'learn' in d['arms'] else ['is']):
            target=by_arm[d['arms'].index(arm)]
            print(arm,'wins / losses',[(sum(x[0]>y[0] for x,y in zip(target,a,strict=True)),
                                        sum(x[0]<y[0] for x,y in zip(target,a,strict=True))) for a in by_arm])
            print(arm,'errors by digit', [sum(sum(r[4][k])-r[4][k][k] for r in target) for k in range(10)])


if __name__=='__main__':
    for key in sys.argv[1:] or ['iy','iy_mnist','ja','ja_mnist']:
        report(key)
