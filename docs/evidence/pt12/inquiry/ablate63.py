"""Exploratory 2x2 diagnosis. Local only, 24 replies, no final gate."""
from study63 import HERE,g,z,s,old,PARAMS,tasks

from vibeweights.inquiry12 import Inquiry


def local(a,b,judge,reserve,information):
    pupil = Inquiry(a,b,[],PARAMS,controls=4 if reserve else 1,budget=24 if reserve else 25)
    model = pupil._local
    # For the no-reservation ablation all 24 questions must be freely chosen.
    if not reserve:
        pupil._reserved = ()
    controls = list(pupil._reserved)
    for _ in range(24-len(controls)):
        if information:
            token,x = pupil.issue()
        else:
            # Temporarily mark controls unavailable at the end of the journal.
            # The old learner never sees their labels or loses a settled prefix.
            n = len(model._events)
            model._events.extend((model.keys.index(x),None,0) for x in controls)
            token,x = model.issue()
            del model._events[n:n+len(controls)]
        if x in controls:
            raise ValueError('reserved question used')
        model.reply(token,judge(x))
    for x in controls:
        model._events.append((model.keys.index(x),judge(x),1))
        model._cache = None
    questions = [x for _,x,_,_ in pupil.history]
    if len(questions)!=24 or len(set(questions))!=24:
        raise ValueError('bad lesson')
    return model.contest().head,questions


def run(data,source):
    from json import loads
    logged = loads((HERE/source).read_bytes())
    cells,stats = {},{}
    for reserve in (False,True):
        for info in (False,True):
            name = ('gain' if info else 'old')+('-hold' if reserve else '')
            items = []
            for i,(a,b,_,judge,exam) in enumerate(data):
                head,qs = local(a,b,judge,reserve,info)
                tag = g.digest(head)
                cells[tag] = head
                if reserve==info:
                    r = logged['rows'][i]
                    key = '63-self' if reserve else 'local'
                    if tag!=r['methods'][key]['id'] or qs!=r['lessons']['63' if reserve else 'local']:
                        raise ValueError('unmatched anchor')
                items.append(dict(id=tag,queries=qs))
            stats[name] = dict(rows=items)
    cold = s.old.s.evaluate_later(cells,data[0][-1])
    for name,obj in stats.items():
        scores = [sum(y==t[3](x) for y,x in zip(cold[row['id']],t[-1],strict=True))
                  for row,t in zip(obj['rows'],data,strict=True)]
        obj.update(tasks=scores,total=sum(scores))
        print(source,name,sum(scores),scores,flush=True)
    return stats


if __name__=='__main__':
    s.old.save(HERE/'ablation.json',dict(fruit=run(list(old.tasks()),'fruit.json'),
                                        switches=run(list(tasks()),'result.json')))
