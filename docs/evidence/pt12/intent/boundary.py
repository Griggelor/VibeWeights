"""Exploratory follow-up. Change checks only, then test detached recognition."""
from pathlib import Path
import sys
import panel
import trial as t
import dialog
from vibeweights import clarify12 as c, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent


def identify(bank,mode):
    rows = []
    calls = bits = 0
    for i in t.TASKS:
        xs = panel.exam(i)
        seen = set()
        def example(x):
            nonlocal calls
            if x in xs or x in seen:
                raise ValueError('query overlap')
            seen.add(x)
            calls += 1
            return panel.answer(i,x)
        def confirm(x,y):
            nonlocal bits
            if x in xs or x in seen:
                raise ValueError('control overlap')
            seen.add(x)
            bits += 1
            return y==panel.answer(i,x)
        pool = c.NUMBER if panel.is_num(i) else c.WORDS
        models = [m for m in bank if m[0]==e.kind(xs[0])]
        if mode=='contrast':
            k = c.identify(bank,xs[0],example,confirm)
        else:
            x = e.distinguish(models,pool,[]) if mode=='single' else pool[0]
            y = example(x)
            same = [m for m in models if e.infer(m,x)==y]
            k = None
            if len(same)==1 and (mode=='single' or confirm(pool[1],e.infer(same[0],pool[1]))):
                k = e.digest(same[0])
        correct = {e.digest(m) for m in models if all(e.infer(m,x)==panel.answer(i,x) for x in xs)}
        rows.append(dict(available=bool(correct),answered=k is not None,correct=k in correct))
    return dict(correct=sum(r['correct'] for r in rows),available=sum(r['available'] for r in rows),
                wrong=sum(r['answered'] and not r['correct'] for r in rows),
                open=sum(not r['answered'] for r in rows),calls=calls,bits=bits,rows=rows)


def run():
    data = t.read()
    bank = t.start()
    results = {}
    primary = None
    for hosts in (t.MAIN,t.MAIN[::-1],*((h,) for h in t.HOSTS)):
        before = t.episode(bank,data,hosts)
        after = t.episode(bank,data,hosts,boundary=True)
        if before['contacts']!=after['contacts'] or before['usable']!=after['usable']:
            raise ValueError('different budget')
        if hosts==t.MAIN:
            primary = after['result']
        changes = [after['index'][k] for k,v in after['result']['decisions'].items()
                   if v!=before['result']['decisions'][k]]
        results['/'.join(hosts)] = changes
    payload = l.export(primary)
    student = l.load(payload)
    report = dict(changes=results)
    for name in ('single','fixed','contrast'):
        report[name] = identify(list(student[0].values()),name)
    for name in ('fixed','serial','active','uniform'):
        report['binary_'+name] = dialog.score(student,name)[0]
    report['long_uniform'] = dialog.score(student,'uniform',limit=6)[0]
    for name,stats in report.items():
        print(name,{k:v for k,v in stats.items() if k!='rows'})
    return report,payload


if __name__=='__main__':
    report,payload = run()
    for name,data in [('boundary',e.encode(report)),('vetted',payload)]:
        path = ROOT/(name+'.json')
        if sys.argv[1:]==['--record']:
            path.write_bytes(data+b'\n')
        elif path.read_bytes()!=data+b'\n':
            raise ValueError('different replay')
