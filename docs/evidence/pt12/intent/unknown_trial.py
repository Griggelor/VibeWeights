"""Fresh operations. Evaluate mistaken identification separately from coverage."""
from pathlib import Path
import sys
import panel
import unknown
import dialog
from vibeweights import clarify12 as c, intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent


def challenge(student,mode):
    rows = []
    for j,text in enumerate(unknown.TEXT):
        xs = panel.exam(0 if j<10 else 8)
        seen = set()
        def example(p):
            if p in seen or p in xs:
                raise ValueError('reused point')
            seen.add(p)
            return unknown.answer(j,p)
        def confirm(p,y):
            return example(p)==y
        if mode=='contrast':
            k = c.identify(list(student[0].values()),xs[0],example,confirm)
        else:
            k,trace = c.ask(student,text,xs[0],confirm,policy=mode,limit=6)
        if any(all(e.infer(m,p)==unknown.answer(j,p) for p in xs)
               for m in student[0].values() if m[0]==e.kind(xs[0])):
            raise ValueError('known procedure in negative control')
        rows.append(dict(index=j,wrong=k is not None,questions=len(seen)))
    return dict(wrong=sum(row['wrong'] for row in rows),calls=sum(row['questions'] for row in rows),
                rows=rows)


def run():
    unknown.selfcheck()
    student = l.load((ROOT/'vetted.json').read_bytes().rstrip(b'\n'))
    report = {}
    for mode in ('fixed','serial','active','uniform','contrast'):
        case = challenge(student,mode)
        print(mode,'unknown',case['wrong'],case['calls'],[r['index'] for r in case['rows'] if r['wrong']])
        report[mode] = case
    for mode in ('fixed','serial','active','uniform','missing','flipped'):
        fault = mode if mode in ('missing','flipped') else ''
        row,_ = dialog.score(student,'uniform' if fault else mode,limit=6,fault=fault)
        print(mode,'panel',{k:v for k,v in row.items() if k!='rows'})
        report['panel_'+mode] = row
    return report


if __name__=='__main__':
    raw = e.encode(run())+b'\n'
    path = ROOT/'unknown_trial.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
