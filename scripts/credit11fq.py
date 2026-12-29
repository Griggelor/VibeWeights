"""Rebuild FK from the chosen trajectory. Evaluate three frozen heads on new starts."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random

import numpy as np

from vibeweights.assess11fa import ACTIONS, Head as Prior, encode, pin
from vibeweights.initiative11fe import Initiative
from vibeweights.outcome11fk import Audit, Head, Learner, SCALE, WIDTH
if __package__:
    from . import outcome11fk as fk
else:
    import outcome11fk as fk

SOURCE = '0f29884efc73c0e2e255e9920d39a87bcf38928dbf5b902bf18284a03fc91c3e'
ORIGINAL = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
TEST = range(464,496)
PLANS = ('split','matched')
NAMES = ('fk','shuffled','plain')


def load():
    raw = (ORIGINAL/'feedback11fk/outcome11fk.json').read_bytes()
    if pin(raw)!=SOURCE:
        raise ValueError('different observations')
    data = json.loads(raw)
    old = Prior.unpack((ORIGINAL/'assessment11fa/head11fa.json').read_bytes(),data['base']['pin'])
    return old,Initiative(tuple(data['initiative']['weights'])),data['training'],data['head']


def restore(old,extra,training):
    """Regenerate the offers without buying any answers or scoring an exam."""
    learner = Learner()
    due = defaultdict(list)
    examples = []
    def deliver():
        for key,reports in due.pop(learner.clock,()):
            learner.settle(key,reports)
    for index,block in enumerate(training):
        deliver()
        seed = fk.TRAIN[index]
        if seed!=block['seed'] or pin(learner.head().pack())!=block['before']:
            raise ValueError('different history')
        entries = iter(block['entries'])
        for group in fk.fa.TEACHING:
            parent,state,_ = fk.fa.history(group,seed)
            base = pin(parent.pack())
            for profile in fk.fa.PROFILES:
                draw,plan,prob,n,paid,_,own,_,key,rows = next(entries)
                cases,options = fk.inputs(seed,profile,parent,state)
                split,capped = fk.offers(old,extra,cases,options)
                matched = fk.equal_spend(split,capped)
                ticket = learner.issue(learner.serial,base,cases,options,split,matched,draw)
                actions = split if ticket.choice=='split' else matched
                if ((plan,prob,n,key)!=(ticket.choice,ticket.eighths,len(ticket.items),ticket.key)
                        or paid!=sum(map(fk.PRICE.get,actions)) or own!=actions[len(cases):].count('check')):
                    raise ValueError('different purchase')
                reports = None if rows is None else tuple(Audit(*r,key) for r in rows)
                due[index+2].append((key,reports))
                by_slot = {slot:x for slot,_,x in ticket.items}
                for r in reports or ():
                    if r.action!='hold':
                        examples.append((r,by_slot[r.slot],7//ticket.eighths))
        if next(entries,None) is not None:
            raise ValueError('extra examples')
        learner.advance(index)
    while due:
        deliver()
        learner.advance(learner.clock)
    if learner.pending:
        raise ValueError('missing reports')
    return learner.head(),examples


def batch(examples, *, shuffle=False, weighted=True):
    """Independent batch fit. A shuffled control preserves missing replies and usage."""
    rng = Random(464)
    rows = []
    changed = 0
    for action in ACTIONS:
        group = [(r,x,w) for r,x,w in examples if r.action==action]
        labels = [r.correct for r,_,_ in group if r.correct is not None]
        if shuffle:
            rng.shuffle(labels)
        labels = iter(labels)
        gram = np.eye(WIDTH)*16
        rhs = np.zeros(WIDTH)
        for report,features,weight in group:
            y = None if report.correct is None else next(labels)
            changed += int(y!=report.correct)
            value = (0 if y is None else 1 if y else -4)*report.uses
            x = np.asarray(features,dtype=float)/SCALE
            factor = weight if weighted else 1
            gram += np.outer(x,x)*factor
            rhs += x*value*factor
        rows.append(tuple(round(float(v),9) for v in np.linalg.solve(gram,rhs)))
    return Head(tuple(rows)),changed


def fit(old,extra,training,expected):
    head,examples = restore(old,extra,training)
    if pin(head.pack())!=expected or batch(examples)!=(head,0):
        raise ArithmeticError('different learned head')
    shuffled,count = batch(examples,shuffle=True)
    plain,_ = batch(examples,weighted=False)
    return (head,shuffled,plain),count


def compare(heads,old,extra,seed,group,profile,parent,state):
    choices = []
    fallback = []
    def planner(a,b,cases,options,i):
        split,capped = fk.offers(a,b,cases,options)
        matched = fk.equal_spend(split,capped)
        fallback.append(matched!=capped)
        choices.extend(h.choose(cases,options,split,matched) for h in heads)
        return dict(split=split,matched=matched)
    sheet = fk.ff.freeze(seed,group,profile,parent,state,old,extra,planner=planner,names=PLANS)
    raw = fk.ff.evaluate(seed,group,profile,parent,sheet,names=PLANS)
    if raw['split']['paid']!=raw['matched']['paid']:
        raise ArithmeticError('different spend')
    scores = {k:[v['paid'],v['own'],v['missing'],*v['regular'][:2],*v['change'][:2]]
              for k,v in raw.items()}
    return dict(seed=seed,group=group,profile=profile,choices=choices,fallback=fallback[0],
                proof=sheet[-1],scores=scores)


def passed(rows):
    differences = defaultdict(lambda:[0,0,0])
    for r in rows:
        a,b = [v[3]-4*v[4] for v in (r['scores'][p] for p in PLANS)]
        choice,other,_ = r['choices']
        ours = a if choice=='split' else b
        by_seed = differences[r['seed']]
        for i,score in enumerate((a,b,a if other=='split' else b)):
            by_seed[i] += ours-score
    if set(differences)!=set(TEST):
        raise ValueError('incomplete starts')
    return all(sum(d)>0 and sum(x>0 for x in d)>sum(x<0 for x in d) and sum(sorted(d)[:-2])>0
               for d in zip(*differences.values(),strict=True))


def run():
    old,extra,training,expected = load()
    heads,count = fit(old,extra,training,expected)
    digests = {name:pin(h.pack()) for name,h in zip(NAMES,heads,strict=True)}
    del training
    rows = []
    for seed in TEST:
        for group in fk.fa.TEACHING:
            parent,state,_ = fk.fa.history(group,seed)
            base = pin(parent.pack())
            for p in fk.fa.PROFILES:
                rows.append(compare(heads,old,extra,seed,group,p,parent,state))
            if pin(parent.pack())!=base:
                raise ArithmeticError('changed parent')
    return dict(schema='vw-fq-1',published=0,source=SOURCE,heads=digests,changed=count,
                rows=rows,passed=passed(rows))


if __name__=='__main__':
    print(encode(run()).decode())
