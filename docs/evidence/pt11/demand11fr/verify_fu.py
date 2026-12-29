"""Recompute the archived selection and budget accounting with Python alone."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

PIN = '7acc5237afc3bb14d69cdc584ff1dc0d8ad470fa15a199a3c265fa7c542b66e1'


def need(ok):
    if not ok:
        raise ValueError('inconsistent FU evidence')


def check(data):
    choices = ['local','target','part','both']
    need(data['schema']=='vw-fu-1' and data['choices']==choices)
    need(data['published']==0 and data['native_read'] is False and data['eligible'] is False)
    need([g['start'] for g in data['test']]==list(range(113752,113776)))
    for b in ('bits','calls'):
        past = data['history'][b]
        need(len(past)==24)
        totals = data['totals'][b]
        summed = {a:[0]*14 for a in totals['arms']}
        for group in data['test']:
            row = group['budgets'][b]
            x = group['features']
            near = sorted(range(24),key=lambda i:sum(abs(v-w) for v,w in
                          zip(x,past[i][0],strict=True)))[:5]
            gain = [sum(past[i][1][0]-past[i][1][j] for i in near)/5 for j in range(4)]
            best = gain.index(max(gain if x[1] else gain[:2]))
            need(row['decision']==dict(nearest=near,savings=gain,action=choices[best]))
            need(row['price'] in ([12,108,36],[11,110,33] if b=='bits' else [12,120,36]))
            ranks = row['ranks']
            need(0 <= ranks['winner'] <= ranks['reordered'] <= ranks['steps'] <= 8)
            m = row['metrics']
            need(m['all'][8:10]==[6,1-group['start']%2])
            need(m['both'][12]==m['part'][12]==m['shuffle'][12]==m['swap'][12])
            need(m['full'][12]==m['full_target'][12]>m['both'][12])
            for name in summed:
                key = {'chosen':choices[best],
                       'swapped_choice':['local','target','shuffle','swap'][best]}.get(name,name)
                values = m[key]
                need(all(type(v) is int and v>=0 for v in values))
                right,wrong,false,old,missing,cost,won,lost,review,no,gone,good,read,changed = values
                need(right+wrong+missing==36 and cost==5*wrong+missing+4*false and not old)
                need(right==m['local'][0]+won-lost and no<=review<=6 and good<=gone<=changed<=8)
                summed[name] = [a+c for a,c in zip(summed[name],values,strict=True)]
        need({a:dict(zip(data['fields'],v,strict=True)) for a,v in summed.items()}==totals['arms'])
        need(summed['target'][0]<summed['local'][0] and not totals['anchor'])
        need(summed['chosen'][2]>0 and not totals['joint'])


def faults(data):
    paths = [('eligible',),('totals','bits','arms','target','right'),
             ('test',0,'start'), ('test',0,'budgets','bits','price',0),
             ('test',0,'budgets','calls','decision','savings',1),
             ('test',0,'budgets','bits','decision','nearest',2)]
    paths += [('test',0,'budgets','bits','metrics','both',i) for i in range(14)]
    for path in paths:
        copy = deepcopy(data)
        node = copy
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] += 1
        try:
            check(copy)
        except ValueError:
            continue
        raise ArithmeticError(path)
    return len(paths)


if __name__ == '__main__':
    raw = Path(__file__).with_name('transfer11fu.json').read_bytes()
    need(sha256(raw).hexdigest()==PIN)
    data = json.loads(raw)
    check(data)
    print('FU OK', faults(data))
