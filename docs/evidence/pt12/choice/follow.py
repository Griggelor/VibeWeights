"""Blind confirmation controls. All candidate scoring happens after teaching."""
from collections import Counter
import sys
import compare as t
from review import review

c,g = t.c,t.g
ARMS = ('shop','fixed3','shift3','reverse','local','audit','narrow','own_audit','repeat')


def lesson(tr,extra,lines,judge,mode):
    asked,readings = {},set()
    def read(k,x):
        if (k,x) in readings or x not in tr:
            raise ValueError('invalid call')
        readings.add((k,x))
        return lines[k][(tr.index(x)+(5 if mode=='shift3' else 0))%len(tr)]
    def ask(x):
        if x not in tr+extra or x in asked or len(asked)>=12:
            raise ValueError('bad independent probe')
        asked[x] = judge(x)
        return asked[x]
    pupil = c.Student(tr,extra)
    pupil.visit('self',None,ask,budget=4)
    if mode in ('local','own_audit','fixed3'):
        path = []
        for j,k in enumerate(lines):
            policy = ('all' if j<3 else 'sample') if mode=='fixed3' else 'local'
            path.append(pupil.visit(k,lambda x:read(k,x),ask,policy=policy))
    else:
        order = list(lines)
        if mode=='reverse':
            order.reverse()
        pupil,path = c.shop(pupil,order,read,ask,refinements=3)
    if len(asked)>8 or len(readings)>80:
        raise ValueError('first budget exceeded')
    before = pupil.head
    pupil = c.Student.load(pupil.dump(),tr,extra)
    if mode in ('audit','narrow','own_audit'):
        out = review(pupil,ask,expand=mode!='narrow')
        head,status = out['head'],out['status']
    elif mode=='repeat':
        head = pupil.visit('self',None,ask,budget=4)['head']
        status = 'keep' if head==before else 'replace'
    else:
        head,status = before,'keep'
    if any(g.infer(head,x)!=y for x,y in asked.items()):
        raise ValueError('lost a verified label')
    return dict(head=head,before=before,reads=len(readings),bits=len(asked),status=status)


def measure(name):
    (tr,extra,exam),hosts,truth = t.panel(name)
    records = {m:[] for m in ARMS}
    cells = {}
    for i in range(len(hosts[t.HOSTS[0]]['deltas'])//24):
        lines = {str(j):hosts[k]['deltas'][24*i:24*i+24] for j,k in enumerate(t.HOSTS)}
        for mode in ARMS:
            row = lesson(tr,extra,lines,lambda x:truth(i,x),mode)
            for key in ('head','before'):
                w = row[key]
                row[key] = g.digest(w)
                cells[row[key]] = w
            records[mode].append(row)
    cold = t.s.evaluate_later(cells,exam)
    result = {}
    for mode,rows in records.items():
        total = Counter()
        tasks = []
        for i,row in enumerate(rows):
            old = cold[row['before']]
            new = cold[row['head']]
            hits = 0
            for x,a,b in zip(exam,old,new,strict=True):
                y = truth(i,x)
                hits += b==y
                total['gained'] += int(a!=y and b==y)
                total['lost'] += int(a==y and b!=y)
            tasks.append(hits)
            total['right'] += hits
            total[row['status']] += 1
            total['bits'] += row['bits']
            total['reads'] += row['reads']
        print(name,mode,dict(total))
        result[mode] = dict(total,tasks=tasks)
    if records['reverse']!=records['shop']:
        raise ValueError('identity or presentation order dependence')
    return dict(scores=result,models=[cells[r['head']] for r in records['shop']],
                audited=[cells[r['head']] for r in records['audit']])


if __name__=='__main__':
    for name in sys.argv[1:]:
        t.save(t.ROOT/(name+'-follow.json'),measure(name))
