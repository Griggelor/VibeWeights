"""Exploratory competition over the next question. Same four-source output rule."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'evidence'/'pt12'/'paths'))
from grow import follow,s,z,g,ROOT


def request(group,loss,mode):
    # Each learner nominates one query under its own beliefs. No label callback
    # here. A reservation is committed only after the competition.
    options = []
    heads = []
    for model in group:
        heads.append(model.contest().head)
        pair = model.issue()
        if pair is None:
            raise ValueError('missing probe')
        j,y,rev = model._events.pop()
        if y is not None or rev or pair[1]!=model.keys[j]:
            raise ValueError('reservation')
        options.append(j)
    # Every learner has seen the same labels. Weight correct past forecasts
    # more heavily without eliminating anyone from future contests.
    tickets = [2**(max(loss)-n) for n in loss] if mode not in ('equal','support') else [1]*len(loss)
    def score(j):
        x = group[0].keys[j]
        yes = sum(w for w,h in zip(tickets,heads) if h and g.infer(h,x))
        dissent = min(yes,sum(tickets)-yes)
        backing = sum(w for w,k in zip(tickets,options) if k==j)
        if mode in ('leader','support'):
            return backing,dissent,-j
        if mode in ('dispute','equal'):
            return dissent,backing,-j
        raise ValueError('unknown policy')
    selected = options[0] if mode=='pooled' else max(set(options),key=score)
    return selected,options,heads


def run(tr,extra,lines,params,judge,mode,limit=24):
    if not 4<=limit<=len(tr)+len(extra):
        raise ValueError('invalid budget')
    group = [z.Growth(tr,extra,v,params) for v in (lines,[],*[[row] for row in lines])]
    loss = [0]*len(group)
    trace = []
    for t in range(limit):
        j,options,heads = request(group,loss,mode)
        x = group[0].keys[j]
        if x in {entry[0] for entry in trace}:
            raise ValueError('repeated charge')
        predictions = [g.infer(h,x) for h in heads]
        y = judge(x)
        if t>=4:
            loss = [n+int(p!=y) for n,p in zip(loss,predictions,strict=True)]
        for model in group:
            model._events.append((j,None,0))
            model.reply(model._ticket(j),y)
        trace.append((x,options,j,predictions))
    return group[0].contest().head,trace,loss


def audit(name):
    data = list(follow() if name=='later' else s.tasks(name))
    params = json.loads((ROOT/'selector.json').read_bytes())['new']['long']
    other = json.loads((ROOT/('growth-'+name+'.json')).read_bytes())
    cells,plans = {},{}
    for mode in ('pooled','equal','leader','dispute'):
        queries,head_ids,losses = [],[],[]
        dissent = moves = 0
        for i,(tr,extra,lines,judge,exam) in enumerate(data):
            head,trace,loss = run(tr,extra,lines,params,judge,mode)
            tag = g.digest(head)
            cells[tag] = head
            head_ids.append(tag)
            losses.append(loss)
            queries.append([x for x,*_ in trace])
            moves += sum(j!=options[0] for _,options,j,_ in trace)
            dissent += sum(len(set(options))>1 for _,options,_,_ in trace)
            if queries[-1][:4]!=other['queries'][i][:4]:
                raise ValueError('changed start')
            if mode=='pooled' and (queries[-1]!=other['queries'][i][:24] or head!=other['models24'][i]):
                raise ValueError('baseline drift')
        plans[mode] = dict(questions=queries,ids=head_ids,losses=losses,
                           contested=dissent,changed=moves)
    cold = s.old.s.evaluate_later(cells,exam)
    for k,row in plans.items():
        scores = [sum(a==data[i][3](x) for a,x in zip(cold[tag],exam,strict=True))
                  for i,tag in enumerate(row['ids'])]
        row.update(tasks=scores,right=sum(scores))
        print(name,k,sum(scores),scores,row['changed'],row['contested'],flush=True)
    return plans


if __name__=='__main__':
    s.old.save(ROOT.parents[2]/'PT12N61_QUESTIONS.json',{n:audit(n) for n in ('new','later')})
