"""Paired effects and robustness after withholding the two best groups."""
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MODES = ('all','half','none')


def check(ok, label):
    if not ok:
        raise ValueError('bad panel: '+label)


def audit(panel, name):
    start,groups,narms = {'lm':(0,6,13),'lq':(0,12,16),'lt':(12,12,6),'lv':(24,12,6)}[name]
    check(type(panel['published']) is int and panel['published']==0,'publication')
    rows = panel['rows']
    layout = [(f,m,t) for f in range(start,start+groups) for m in MODES for t in range(11)]
    base, ids, choices = {}, {}, {}
    check(len(rows)==len(layout),'length')
    for r,(f,m,t) in zip(rows,layout,strict=True):
        check((r['f'],r['mode'],r['t'])==(f,m,t),'order')
        arms = r['arms']
        check(len(arms)==narms and arms.keys()==rows[0]['arms'].keys(),'methods')
        check(base.setdefault((f,t),arms['own'])==arms['own'],'local')
        if name=='lv':
            decision = r['choice']
            check(choices.setdefault((f,m),decision)==decision and
                  set(decision)=={'learn','safe','majority'} and
                  all(k in arms and k!='shifted' for k in decision.values()),'choice')
        for k,a in arms.items():
            if narms==6:
                mapping = a['ids']
                used = [j for j in mapping if j!=-1]
                check(len(mapping)==6 and len(used)==len(set(used)) and
                      all(type(j) is int and 0<=j<6 for j in used)
                      and ids.setdefault((f,m,k),mapping)==mapping,'assignment')
                if k in ('evidence','calibrated','both'):
                    check(all(i in (-1,j) for i,j in zip(mapping,arms['latest']['ids'],strict=True)),
                          'added pair')
                if k=='shifted':
                    selected = arms['evidence']['ids']
                    check(mapping==selected[-1:]+selected[:-1],'shift')
                if not used:
                    check(a==arms['own'],'empty contribution')
            for phase,n in (('later',12),('fixed',48)):
                row = a[phase]
                if phase=='later' and t==10:
                    check(row is None,'unavailable label')
                    continue
                check(len(row)==(3 if narms==6 else 6) and
                      all(type(i) is int and 0<=i<=n for i in row),'counts')
                h,g,b = row[:3]
                own = arms['own'][phase][0]
                check(h==own+g-b and g<=n-own and b<=own and
                      (k!='own' or g+b==0),'effects')
                if narms!=6:
                    initial = arms['start'][phase][0]
                    check(h==initial-row[3]+row[4] and row[3]<=initial and row[4]<=n-initial
                          and g+b<=row[5]<=n-own+b,'retention')
    return rows


def metrics(rows,mode,key,phase,price=1,control='own'):
    diff = Counter()
    selected = Counter()
    values = []
    for r in rows:
        if mode!='combined' and mode!=r['mode']:
            continue
        if (phase=='fixed')!=(r['t']==10):
            continue
        def value(method):
            return r['arms'][r.get('choice',{}).get(method,method)][phase]
        a,b = value(key),value(control)
        values.append(a)
        diff[r['f']] += a[1]-b[1]-price*(a[2]-b[2])
        if r['t'] in (0,10):
            selected[r.get('choice',{}).get(key,key)] += 1
    ds = list(diff.values())
    sums = list(map(sum,zip(*values,strict=True)))
    return dict(counts=sums, score=sums[1]-price*sums[2], difference=sum(ds),
                wins=sum(v>0 for v in ds),losses=sum(v<0 for v in ds),
                rest=sum(sorted(ds)[:-2]),groups=ds,selection=dict(selected))


def report(name):
    rows = audit(json.loads((HERE/(name+'.json')).read_bytes()),name)
    methods = list(rows[0]['arms'])+list(rows[0].get('choice',{}))
    for mode in (*MODES,'combined'):
        for method in methods:
            outputs = [metrics(rows,mode,method,p) for p in ('later','fixed')]
            print(name,mode,method,*[(o['counts'],o['wins'],o['losses'],o['rest']) for o in outputs],
                  outputs[0]['selection'])
    if name=='lv':
        for price,key in ((1,'learn'),(4,'safe')):
            for ref in ('own','latest','both','calibrated','evidence','majority'):
                print('combined',key,ref,*[metrics(rows,'combined',key,p,price,ref)
                                           for p in ('later','fixed')])


if __name__ == '__main__':
    for name in sys.argv[1:] or ('lm','lq','lt','lv'):
        report(name)
