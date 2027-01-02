"""Offline generations. Test outcomes are opened only after all heads are exported."""
from collections import Counter
import json
from pathlib import Path
import sys
import study64 as study
from study64 import HERE,c,g,worlds64
from vibeweights.dream_offline import Experience, rehearse, assess, START


def archive(data):
    lessons = []
    for _,_,_,pool,_,truth in data:
        seen,answer = study.bill(pool,truth)
        replies = []
        def observe(x):
            y = answer(x)
            replies.append((x,y))
            return y
        asked,mask = c.baseline(pool,observe)
        if asked!=seen or len(seen)!=24:
            raise ValueError('billing mismatch')
        lessons.append((Experience(tuple(pool),tuple(replies)),mask))
    return lessons


def run(seed,training,bank,testing):
    learned = rehearse(training,bank,seed)
    random = rehearse(training,bank,seed,random_parents=True)
    if learned.proposals!=random.proposals:
        raise ValueError('unequal search budget')
    rows = []
    plans = [('learn',learned.proposed,bank),('fixed',START,bank),
             ('random',random.proposed,bank),('empty',learned.proposed,{})]
    export = []
    for i,(history,mask) in enumerate(testing):
        methods = {name:assess(history,pop,prior,seed+i) for name,pop,prior in plans}
        if any(m['local']!=mask for m in methods.values()):
            raise ValueError('local control mismatch')
        heads = dict(local=mask,awake=methods['learn']['awake'])
        for name,result in methods.items():
            heads[name+'16'] = result['imagined']
            heads[name+'24'] = result['head']
        released = 'fixed' if learned.released==START else 'learn'
        heads.update(released16=heads[released+'16'],released24=heads[released+'24'])
        export.extend(heads.values())
        rows.append(dict(methods=methods,heads=heads,queries=list(dict(history.rows))))
    return dict(learned=vars(learned),random=vars(random),rows=rows),export


def score(plan,export,data):
    cold = iter(c.cold(export))
    summary = {}
    for row,(name,_,_,_,exam,truth) in zip(plan['rows'],data,strict=True):
        row['key'] = name
        scores = {}
        for mode in row['heads']:
            out = next(cold)
            pairs = [(out[int(x,2)],truth(x)) for x in exam]
            fp,fn = pairs.count((1,0)),pairs.count((0,1))
            scores[mode] = 32-fp-fn
            summary.setdefault(mode,Counter()).update(right=scores[mode],fp=fp,fn=fn)
        row['scores'] = scores
    plan['summary'] = summary
    print(plan['learned']['validation'],{m:s['right'] for m,s in summary.items()},flush=True)
    return plan


if __name__=='__main__':
    import transfer64
    training = [t for t,_ in archive(worlds64.cases('learn'))]
    bank = c.memories()
    data = transfer64.cases()
    testing = archive(data)
    plans = [run(seed,training,bank,testing) for seed in study.SEEDS]
    for seed,(plan,export) in zip(study.SEEDS,plans,strict=True):
        study.save(HERE/f'offline{seed}.json',score(plan,export,data))
