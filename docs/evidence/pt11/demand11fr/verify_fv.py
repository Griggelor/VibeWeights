"""Recompute paired FV costs, gains, view isolation and decision by row."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

PIN = 'c431286d9cfc53cbd0299726cbfdb7acb2351b38a5c4c8cfdce4f27a3656100a'


def require(ok):
    if not ok:
        raise ValueError('inconsistent FV evidence')


def check(data):
    require(data['schema']=='vw-fv-1' and data['native_read'] is False
            and data['published']==0 and data['eligible'] is False)
    views = ('original','misleading')
    require([(r['start'],r['view']) for r in data['groups']]==
            [(i,v) for i in range(113776,113800) for v in views])
    for key in ('eleven','bits','calls'):
        invariant = {}
        for v in views:
            final = data['totals'][v][key]
            sums = {a:[0]*14 for a in final['arms']}
            for g in data['groups']:
                if g['view']!=v:
                    continue
                rows = g['budgets']
                r = rows[key]
                if type(r) is str:
                    require(r in ('eleven','bits'))
                    r = rows[r]
                n,s,t = r['price']
                require(t==3*n and s in (9*n,10*n))
                expected = 11 if key=='eleven' or g['start']==113785 or (
                    key=='bits' and s==10*n) else 12
                require(n==expected)
                m = r['metrics']
                for a in sums:
                    x = m[a]
                    require(all(type(i) is int and i>=0 for i in x))
                    right,wrong,false,missing,old,cost,won,lost,review,no,held,read,bonus,changed = x
                    require(right+wrong+missing==36 and cost==missing+5*wrong+4*false)
                    require(right==m['local'][0]+won-lost and not old)
                    require(no<=review<=3 and read<=held and changed<=n-4 and bonus<=read)
                    sums[a] = [i+j for i,j in zip(sums[a],x,strict=True)]
                require(m['fv'][8:13]==m['swap'][8:13])
                require(m['fv'][9]==(g['start']%2==0 and v=='original'))
                require(m['repeat'][9]==1-g['start']%2)
                fixed = [r['price'],*[m[a] for a in ('local','target','repeat','repeat_part')]]
                require(invariant.setdefault(g['start'],fixed)==fixed)
                if g['start']==113785:
                    require(len(g['exceptions']['calls'])==(9 if v=='original' else 8))
                    require(g['exceptions']['calls']==g['exceptions']['bits'])
                    for row in g['exceptions']['calls'].values():
                        require(row[0]==[12,108,36] and row[1]+row[4]==36 and row[6]==row[4])
                else:
                    require(not g['exceptions'])
            require({a:dict(zip(data['fields'],s,strict=True)) for a,s in sums.items()}==final['arms'])
            require(sums['fv'][7]>0 and final['passed'] is False)
    require(data['primary_passed'] is False)


def faults(data):
    paths = [('primary_passed',),('groups',0,'start'),('totals','original','bits','passed'),
             ('groups',0,'budgets','eleven','price',0)]
    paths += [('groups',1,'budgets','eleven','metrics','fv',i) for i in range(14)]
    for path in paths:
        changed = deepcopy(data)
        node = changed
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] += 1
        try:
            check(changed)
        except ValueError:
            continue
        raise ArithmeticError(path)
    return len(paths)


if __name__ == '__main__':
    raw = Path(__file__).with_name('transfer11fv.json').read_bytes()
    require(sha256(raw).hexdigest()==PIN)
    data = json.loads(raw)
    check(data)
    print('FV OK',faults(data))
