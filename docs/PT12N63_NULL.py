"""Post-hoc sensitivity of the N63 analogy to arbitrary weight permutations."""
import json
from pathlib import Path
from random import Random
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'evidence'/'pt12'/'inquiry'))
import reflection63 as r


def shuffled(heads,seed):
    rng = Random(seed)
    for h in heads:
        weights = h['weights'][:]
        rng.shuffle(weights)
        yield dict(h,weights=weights)


def run():
    data = list(r.tasks())
    heads = list(r.memory())
    ref = json.loads((r.HERE/'reflection.json').read_bytes())
    original = json.loads((r.HERE/'result.json').read_bytes())
    rows,models = {},{}
    lessons = []
    for i,(a,b,_,judge,exam) in enumerate(data):
        keys = original['rows'][i]['lessons']['63']
        fit = {x:judge(x) for x in keys[:20]}
        check = {x:judge(x) for x in keys[20:]}
        frozen = r.replay(a,b,[],fit)
        base = r.replay(a,b,[],{**fit,**check})
        lessons.append((fit,check,frozen,base))
    cases = [('analogy',heads),('without4',heads[:3]+heads[4:])]
    cases.extend((str(seed),list(shuffled(heads,seed))) for seed in range(63,96))
    for mode,sources in cases:
        bank = list(r.variants(sources,'analogy'))
        picks = []
        for i,(fit,check,frozen,base) in enumerate(lessons):
            proposed,_,_ = r.closest(bank,fit)
            def loss(head):
                return sum(r.g.infer(head,x)!=y for x,y in check.items())
            accepted = loss(proposed)<loss(frozen)
            if mode in ('analogy','63'):
                exp = ref['analogy' if mode=='analogy' else 'scrambled']['rows'][i]
                if exp['proposed']!=r.g.digest(proposed) or exp['accepted']!=accepted:
                    raise ValueError('unmatched anchor')
            chosen = proposed if accepted else base
            tag = r.g.digest(chosen)
            models[tag] = chosen
            picks.append(tag)
        rows[mode] = dict(size=len(bank),ids=picks)
    cold = r.s.old.s.evaluate_later(models,data[0][-1])
    for name,row in rows.items():
        scores = [sum(y==t[3](x) for y,x in zip(cold[tag],t[-1],strict=True))
                  for tag,t in zip(row['ids'],data,strict=True)]
        row.update(tasks=scores,total=sum(scores))
    scores = [rows[str(seed)]['total'] for seed in range(64,96)]
    print('original',rows['analogy']['tasks'],'without4',rows['without4']['tasks'])
    print('32 more',min(scores),median(scores),max(scores),sum(x>=rows['analogy']['total'] for x in scores))
    print('same head on task 5',sum(rows[str(s)]['ids'][4]==rows['analogy']['ids'][4] for s in range(64,96)))
    return rows


if __name__=='__main__':
    r.s.old.save(HERE/'PT12N63_NULL.json',run())
