"""Post-hoc crossover, preserving the recorded blind run and every question."""
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'evidence'/'pt12'/'validation'))
import confirm62 as trial
from confirm62 import g,s,z


def replay():
    original = json.loads((trial.HERE/'result.json').read_bytes())['result']
    params = json.loads((trial.ROOT/'selector.json').read_bytes())['new']['long']
    cells,plans = {},{}
    data = list(trial.tasks())
    for i,(tr,extra,lines,judge,exam) in enumerate(data):
        for source in ('local','leader','pooled'):
            qs = original[source]['rows'][i]['queries']
            if len(set(qs))!=24 or not set(qs)<=set(tr+extra):
                raise ValueError('bad lesson')
            for label,streams in [('local',[]),('four',lines)]:
                obj = z.Growth(tr,extra,streams,params)
                obj._events = [(obj.keys.index(x),judge(x),1) for x in qs]
                state = obj.contest()
                tag = g.digest(state.head)
                if (source=='local')==(label=='local') and tag!=original[source]['rows'][i]['id']:
                    raise ValueError('unmatched control')
                cells[tag] = state.head
                # Retrospective diagnosis only. These extra labels never affect the exported model.
                unused = [x for x in tr+extra if x not in qs]
                counts = [sum(g.infer(h,x)==judge(x) for x in unused) for h in state.heads]
                plans.setdefault(source+'->'+label,[]).append(dict(id=tag,owner=z.ROUTES[state.winner],
                    picked_test=counts[state.winner],unasked=counts,
                    overlap=len(set(qs)&set(original['local']['rows'][i]['queries'])),
                    positives=sum(judge(x) for x in qs),
                    residual=state.errors[state.winner],mistakes=state.mistakes))
    cold = s.old.s.evaluate_later(cells,exam)
    for k,rows in plans.items():
        for i,row in enumerate(rows):
            row['hits'] = sum(a==data[i][3](x) for a,x in zip(cold[row['id']],exam,strict=True))
        print(k,sum(r['hits'] for r in rows),[r['hits'] for r in rows],rows[3]['owner'],rows[3]['residual'])
    return plans


if __name__=='__main__':
    s.old.save(HERE/'PT12N62_DIAGNOSE.json',replay())
