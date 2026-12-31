"""Paired LL audit of persistent and newly repaired questions. No learner imports."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ('own','latest','seen','new')


def check(ok, where):
    if not ok:
        raise ValueError('LL inconsistent '+where)


def audit(doc, prior):
    check(doc['schema']=='vw-parts-1' and doc['published']==0 and len(doc['rows'])==198,
          'coverage')
    initial, occupied = {}, {}
    for r, ref in zip(doc['rows'],prior['rows'],strict=True):
        check(all(r[k]==ref[k] for k in ('mode','f','t')), 'order')
        f,mode,t = r['f'],r['mode'],r['t']
        check(0 < r['occupied'] <= 2048 and occupied.setdefault(f,r['occupied'])==r['occupied'],
              'occupancy')
        for k in ARMS:
            a = r[k]
            if k in ('latest','own'):
                check({p:v for p,v in a.items() if p!='transition'}==ref[k], 'LJ reference')
            for phase,n in (('later',12),('fixed',48)):
                if phase=='later' and t==10:
                    check(a[phase] is None, 'future')
                    continue
                hits,g,b = a[phase]
                base = r['own'][phase][0]
                check(0<=g<=n-base and 0<=b<=base and hits==base+g-b,'effects')
            table = a['transition']
            check(len(table)==16 and all(type(v) is int and v>=0 for v in table)
                  and sum(table)==48,'counts')
            start = [sum(table[j:j+4]) for j in range(0,16,4)]
            now = [sum(table[j::4]) for j in range(4)]
            check(initial.setdefault((f,mode,k),start)==start,'initial totals')
            check(t or sum(table[::5])==48,'initial diagonal')
            check([now[1]+now[3],now[1],now[2]]==a['fixed'],'final totals')
            local = [sum(v for j,v in enumerate(table) if 2*(j>>3)+(j>>1)%2==i)
                     for i in range(4)]
            check(local==[r['own']['transition'][j] for j in (0,3,12,15)],'local history')
    return occupied


def report(rows):
    for mode in ('all','half','none'):
        panel = [r for r in rows if r['mode']==mode]
        for phase,t in (('later',None),('fixed',0),('fixed',10)):
            group = [r for r in panel if (r['t']<10 if t is None else r['t']==t)]
            print(mode,phase,t)
            for k in ARMS:
                scores = list(map(sum,zip(*(r[k][phase] for r in group),strict=True)))
                counts = list(map(sum,zip(*(r[k]['transition'] for r in group),strict=True))) if t==10 else []
                print(k,scores,counts)
            diff = [sum(r['latest'][phase][0]-r['seen'][phase][0] for r in group if r['f']==f)
                    for f in range(6)]
            print('latest - seen',diff,'rest',sum(sorted(diff)[:-2]))


if __name__ == '__main__':
    raw = (HERE/'lj.json').read_bytes()
    doc = json.loads((HERE/'ll.json').read_bytes())
    check(doc['lj']==sha256(raw).hexdigest(),'source')
    print('occupied',audit(doc,json.loads(raw)))
    report(doc['rows'])
