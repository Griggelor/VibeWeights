"""Compare the range extensions at equal ceilings and expose residual blind spots."""
from pathlib import Path
import sys
import panel
import unknown
import reach
from vibeweights import intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent


def run():
    student = l.load((ROOT/'vetted.json').read_bytes().strip())
    report = {}
    for limit,extra,target in [(n,m,False) for n,m in ((6,0),(5,1),(6,1),(6,2),(6,3))]+[(5,1,True)]:
        def test(fn,xs):
            seen = set()
            def check(pair,y):
                if pair in xs or pair in seen:
                    raise ValueError('data reuse')
                seen.add(pair)
                return fn(pair)==y
            k,trace = reach.dialogue(student,xs[0],check,limit=limit,extra=extra,target=target)
            if len(seen)!=len(trace) or len(trace)>limit+extra:
                raise ValueError('cost drift')
            solved = k is not None and all(e.infer(student[0][k],x)==fn(x) for x in xs)
            return dict(correct=solved,wrong=bool(k and not solved),calls=len(trace))
        original = [test(lambda p:panel.answer(i,p),panel.exam(i)) for i in range(22)]
        novel = [test(lambda p:unknown.answer(i,p),panel.exam(0 if i<10 else 8)) for i in range(20)]
        stops = list(range(10,1001,10))
        delayed = [test(lambda p:str((int(p[0])-int(p[0])//n)*int(p[1])),
                        [('2222','4'),('7','12')]) for n in stops]
        outside = [test(lambda p:str((int(p[0])-int(p[0])//n)*int(p[1])),
                        [('15','4'),('2222','4')]) for n in stops]
        def aggregate(rows):
            return {k:sum(r[k] for r in rows) for k in ('correct','wrong','calls')}
        summary = dict(original=aggregate(original),novel=aggregate(novel),threshold=aggregate(delayed),outside=aggregate(outside))
        print(limit,extra,summary)
        report['target' if target else f'{limit}+{extra}'] = summary
    return report


if __name__=='__main__':
    raw = e.encode(run())+b'\n'
    path = ROOT/'stress.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
