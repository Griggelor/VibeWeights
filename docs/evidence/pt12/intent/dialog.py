"""Binary clarification on unseen paraphrases. Never ask about an exam input."""
from collections import Counter
import json
from pathlib import Path
import sys
import panel
import trial as t
from vibeweights import clarify12 as c, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent


def score(student,method,*,fault='',limit=4):
    models,_ = student
    records = []
    bindings = []
    for variant in (1,2):
        for i in t.TASKS:
            text = panel.TEXT[i][variant]
            xs = panel.exam(i)
            pool = c.NUMBER if panel.is_num(i) else c.WORDS
            if set(xs)&set(pool):
                raise ValueError('exam disclosed')
            calls = []
            def verify(x,y):
                if x not in pool or x in calls:
                    raise ValueError('bad query')
                bit = panel.answer(i,x)==y
                calls.append(x)
                count = len(calls)+limit*len(records)
                if fault=='missing' and count%5==0:
                    return None
                if fault=='flipped' and count%7==0:
                    return not bit
                return bit
            if method=='example':
                cells = [m for m in models.values() if m[0]==e.kind(xs[0])]
                pair = e.distinguish(cells,pool,[])
                calls.append(pair)
                match = [m for m in cells if e.infer(m,pair)==panel.answer(i,pair)]
                k = e.digest(match[0]) if len(match)==1 else None
            else:
                k,trace = c.ask(student,text,xs[0],verify,policy=method,limit=limit)
                if len(trace)!=len(calls):
                    raise ValueError('accounting')
            if k and variant==1:
                bindings.append([text,k])
            available = {ident for ident,m in models.items() if m[0]==e.kind(xs[0])
                         and all(e.infer(m,x)==panel.answer(i,x) for x in xs)}
            records.append(dict(task=i,variant=variant,asked=len(calls),
                                available=bool(available),correct=k in available,answered=k is not None))
    return dict(correct=sum(r['correct'] for r in records),
                wrong=sum(r['answered'] and not r['correct'] for r in records),
                available=sum(r['available'] for r in records),
                open=sum(not r['answered'] for r in records),
                calls=sum(r['asked'] for r in records),rows=records),bindings


def transfer(result,extra):
    obj = dict(bank=result['bank'],bindings=result['bindings']+extra)
    student = l.load(l.export(obj))
    counts = Counter()
    for i in t.TASKS:
        xs = panel.exam(i)
        k = l.route(student,panel.TEXT[i][2],xs[0])
        if not k:
            counts['open'] += 1
        elif all(e.infer(student[0][k],x)==panel.answer(i,x) for x in xs):
            counts['correct'] += 1
        else:
            counts['wrong'] += 1
    return dict(counts)


def run():
    result = t.episode(t.start(),t.read())['result']
    raw = (ROOT/'student.json').read_bytes().rstrip(b'\n')
    if raw!=l.export(result):
        raise ValueError('wrong state')
    student = l.load(raw)
    report = {}
    for method in ('fixed','serial','active','uniform','missing','flipped','example','long'):
        fault = method if method in ('missing','flipped') else ''
        policy = 'active' if fault or method=='long' else method
        row,extra = score(student,policy,fault=fault,limit=6 if method=='long' else 4)
        row['transfer'] = transfer(result,extra)
        print(method,{k:v for k,v in row.items() if k!='rows'})
        report[method] = row
    report['before'] = transfer(result,[])
    print('before',report['before'])
    return report


if __name__=='__main__':
    raw = e.encode(run())+b'\n'
    path = ROOT/'dialog.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
