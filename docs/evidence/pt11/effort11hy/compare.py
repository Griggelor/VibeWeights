"""Read the stored bit masks. Triples count only if all three decisions succeed."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def scores(row, mask):
    bits = int(mask,16)
    singles = [(bits>>(6*k)&63).bit_count() for k in range(4)]
    changed = [item for k,item in enumerate(singles) if row[4]>>k&1]
    full = sum((bits>>(24+3*k)&7)==7 for k in range(24))
    return full,sum(singles),singles[row[3]],sum(changed),sum(singles)-sum(changed)


def paired(a,b):
    diffs = [x-y for x,y in zip(a,b,strict=True)]
    return sum(diffs),sum(x>0 for x in diffs),sum(x<0 for x in diffs)


def report(name):
    data = json.loads((HERE/(name+'.json')).read_bytes())
    compose = name=='io'
    arms = data['arms']
    source = data['rows']
    sizes = [row[7 if compose else 8] for row in source]
    print(name,arms,'sizes',min(sizes),max(sizes))
    groups = sorted({(x[1],x[2]) for x in source})
    gates = {k:[] for k in ([5,6,7] if compose else [0])}
    for group in groups+[None]:
        rows = [x for x in source if group is None or group==(x[1],x[2])]
        cols = list(zip(*[[scores(x,m) for m in x[6 if compose else 7]] for x in rows],strict=True))
        full = [[item[0] for item in col] for col in cols]
        print(group, [sum(x) for x in full])
        for k,passes in gates.items():
            tests = [paired(full[k],full[j]) for j in (range(k) if compose else range(1,6))]
            if group and all(g>0 and w>l for g,w,l in tests):
                passes.append(group)
        if compose or not group:
            print('pairs', [paired(full[7 if compose else 0],x) for x in full])
        if group is None:
            print('triple, single, rare, affected, other')
            for label,col in zip(arms,cols,strict=True):
                print(label,*map(sum,zip(*col,strict=True)))
            changed = 6*sum(x[4].bit_count() for x in rows)
            print('denominators',24*len(rows),24*len(rows),6*len(rows),changed,24*len(rows)-changed)
            if not compose:
                for k,arm in enumerate(arms):
                    calls = [sum(x[6][k][0]//5**w%5>=2 for w in range(4)) for x in rows]
                    print(arm,'work',sum(x[6][k][1] for x in rows),'calls',sum(calls),
                          'stable',sum(n for n,r in zip(calls,rows,strict=True) if r[2]=='stable'))
    print('gates',gates)
    if compose:
        for index in (False,True):
            subset = [row for row in source if row[2]==index]
            print('by world',index)
            for i in range(8):
                print(i, [sum(scores(x,x[6][k])[0] for x in subset if x[0]%8==i) for k in range(len(arms))])


if __name__=='__main__':
    for name in sys.argv[1:] or ['hy','ij','io']:
        report(name)
