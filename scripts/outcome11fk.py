"""One real FA purchase per learning case, then a separate frozen comparison."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import subprocess
import sys

from vibeweights.assess11fa import PRICE, apply, encode, pin, receipt
from vibeweights.experts11el import Council
from vibeweights.outcome11fk import Audit, Head, Learner
from vibeweights.shared11ff import shared
from vibeweights.strategy11ff2 import Strategy
if __package__:
    from . import strategy11ff2 as lab
else:
    import strategy11ff2 as lab

ff,fa,fe = lab.ff,lab.fa,lab.fe
ep = fa.ep
TRAIN = range(368,416)
TEST = range(416,448)
REFERENCE = 'c8688173ba5f975666f1ab452158f54a5d85b4fe4248dc90793573788c397d81'
ARCHIVE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/allocation11ff'
NAMES = ('fk','split','matched','fe','joint','ff2','capped')


def controls():
    raw = (ARCHIVE/'strategy11ff2.json').read_bytes()
    if pin(raw)!=REFERENCE:
        raise ValueError('different earlier strategy')
    data = json.loads(raw)
    return Strategy(*map(tuple,data['weights'])),data['paired_units']


def inputs(seed,p,parent,state):
    cases = fa.notices(seed,p,parent,state)
    return cases,fe.pool(state,frozenset(c.key for c in cases))


def offers(old,extra,cases,options):
    # Only the two plans in the exploration policy. Neither buys anything yet.
    fixed = shared(old,extra,cases,(),4)
    chosen = extra.choose(options,2,excluded=frozenset(c.key for c in cases))
    keys = {o.case.key for o in chosen}
    split = fixed+tuple('check' if o.case.key in keys else 'keep' for o in options)
    cap = sum(map(PRICE.get,split))
    return split,shared(old,extra,cases,options,cap)


def equal_spend(split,capped):
    difference = sum(map(PRICE.get,capped))-sum(map(PRICE.get,split))
    if difference>0:
        raise ArithmeticError('over budget')
    return split if difference<0 else capped


def purchase(learner,old,extra,parent,state,seed,group,p,draw):
    cases,options = inputs(seed,p,parent,state)
    split,capped = offers(old,extra,cases,options)
    matched = equal_spend(split,capped)
    base = pin(parent.pack())
    ticket = learner.issue(learner.serial,base,cases,options,split,matched,draw)
    actions = split if ticket.choice=='split' else matched
    pool = cases+tuple(o.case for o in options)
    result,replies = fa.perform(seed,group,p,parent,pool,actions)
    paid = sum(map(PRICE.get,actions))
    if pin(parent.pack())!=base or paid!=sum(map(PRICE.get,split)):
        raise ArithmeticError('parent or cost changed')
    raw = result.pack()
    # Check every position, even those shared by both plans. Replay only the
    # purchased receipts. A mismatch aborts this trial, without reissuing it.
    table = {c.key:r for c,r in zip(pool,replies,strict=True)}
    rebuilt,checked = apply(parent,base,pool,actions,ff.BUDGET,lambda c,a:table[c.key])
    if checked!=replies or rebuilt.pack()!=raw:
        raise ArithmeticError('unconfirmed purchase')
    model = Council.unpack(raw,pin(raw))
    for i,w in enumerate(ep.WORLDS):
        if model.ask(ep.SCOPE,ep.ROOTS[w],'old',*ep.TERMS).answer!=ep.TERMS[i%2]:
            raise ArithmeticError('lost anchor')
    # Only actual responses to the selected actions leave the buying stage.
    observed = []
    for slot,action,_ in ticket.items:
        w,q = pool[slot].key
        args = ep.SCOPE,'wiederholung '+ep.ROOTS[w],q,*ep.TERMS
        old_answer = parent.ask(*args).answer
        reply = replies[slot]
        expected = (old_answer if action=='keep' or action=='check' and reply is True
                    else reply if action=='teach' else None)
        out = model.ask(*args).answer
        if actions[slot]!=action or out!=expected or old_answer is None:
            raise ArithmeticError('unpaid effect')
        observed.append((slot,action,(w,q),out))
    missing = sum(PRICE[a]>0 and r is None for a,r in zip(actions,replies,strict=True))
    proof = receipt(base,pool,actions,replies,ff.BUDGET,pin(raw))
    return ticket,observed,[paid,missing,actions[len(cases):].count('check'),proof]


def audit(seed,profile,observed,rng,shift,key_id):
    if rng.randrange(8)==0:
        return None
    visits = {}
    reports = []
    for slot,action,key,out in observed:
        if rng.randrange(2):
            continue
        t = fa.turn_of(key[1])
        if t not in visits:
            visits[t] = Counter(fa.ev.visits(seed,t,'both' if shift else 'stable',97))
        n = visits[t][key]
        # No oracle call for zero use, silence or an uninspected position.
        correct = None if not n or out is None else out==fa.current(seed,profile,t,key)
        reports.append(Audit(slot,action,n,correct,key_id))
    return tuple(reports)


def child(stage,payload):
    cmd = [sys.executable,'-B','-W','error',__file__,stage]
    raw = subprocess.check_output(cmd,input=encode(payload),timeout=420)
    return json.loads(raw)


def deliver(learner,queue,restart=False):
    if restart:
        raw = learner.pack()
        data = dict(state=raw.decode(),anchor=pin(raw),queue=queue)
        reloaded = child('restart',data)
    for key,reports in queue:
        learner.settle(key,None if reports is None else tuple(Audit(*r) for r in reports))
    if restart:
        other = Learner.unpack(reloaded['state'].encode(),reloaded['anchor'])
        if other.pack()!=learner.pack() or other.head()!=learner.head():
            raise ArithmeticError('changed state on restart')
        return other
    return learner


def learn(old,extra,seeds=TRAIN):
    learner = Learner()
    queue,records,checkpoints = {},[],[]
    draw,inspect = Random(404368),Random(811368)
    for index,seed in enumerate(seeds):
        due = queue.pop(index,[])
        restart = index==len(seeds)//2
        if restart:
            checkpoints.append([index,len(learner.pending),len(learner.pack()),pin(learner.pack())])
        learner = deliver(learner,due,restart)
        version = pin(learner.head().pack())
        bought = []
        for g in fa.TEACHING:
            parent,state,_ = fa.history(g,seed)
            for p in fa.PROFILES:
                coin = draw.randrange(8)
                ticket,observed,info = purchase(learner,old,extra,parent,state,seed,g,p,coin)
                bought.append((p,ticket,observed,coin,info))
        if version!=pin(learner.head().pack()):
            raise ArithmeticError('feedback within start')
        shift = index>=2*len(seeds)//3
        entries = []
        for p,t,observed,coin,info in bought:
            reports = audit(seed,p,observed,inspect,shift,t.key)
            rows = None if reports is None else [[r.slot,r.action,r.uses,r.correct] for r in reports]
            queue.setdefault(index+2,[]).append((t.key,None if reports is None else [x+[r.ticket] for x,r in zip(rows,reports,strict=True)]))
            entries.append([coin,t.choice,t.eighths,len(t.items),*info,t.key,rows])
        records.append(dict(seed=seed,changed=shift,before=version,entries=entries))
        learner.advance(index)
    while queue:
        if learner.clock in queue:
            learner = deliver(learner,queue.pop(learner.clock))
        learner.advance(learner.clock)
    if learner.pending:
        raise ArithmeticError('unclosed packages')
    return learner,records,checkpoints


def rare(seed,p,sheet,names):
    # Score the subset with exactly one or two applications in this exam.
    exams = (fa.exam(seed,p),[Counter(fa.ev.visits(seed,t,'both',97)) for t in range(ep.TURNS)])
    rows = {k:[[0,0,0],[0,0,0]] for k in names}
    models = {k:Council.unpack(*sheet[2][k][:2]) for k in names}
    for t in range(ep.TURNS):
        for w,q in ep.labels(seed,t):
            amounts = [r[t][w,q] for r in exams]
            if not any(n in (1,2) for n in amounts):
                continue
            correct = fa.current(seed,p,t,(w,q))
            for k,model in models.items():
                answer = model.ask(ep.SCOPE,'wiederholung '+ep.ROOTS[w],q,*ep.TERMS).answer
                slot = 2 if answer is None else int(answer!=correct)
                for j,n in enumerate(amounts):
                    if n in (1,2):
                        rows[k][j][slot] += n
    return rows


def compare(head,old,extra,reference,seed,g,p,parent,state):
    choices = []
    def plan(a,b,cases,options,i):
        split,capped = offers(a,b,cases,options)
        matched = equal_spend(split,capped)
        picked = head.choose(cases,options,split,matched)
        fixed,features = lab.prepare(a,b,cases,options,i)
        if fixed['split']!=split or fixed['matched']!=capped:
            raise ArithmeticError('control drift')
        prior = reference.choose(features,4)
        choices.extend((picked,prior))
        fixed.update(matched=matched,capped=capped)
        return dict(fk=fixed[picked],**fixed,ff2=fixed[prior])
    sheet = ff.freeze(seed,g,p,parent,state,old,extra,planner=plan,names=NAMES)
    scores = ff.evaluate(seed,g,p,parent,sheet,names=NAMES)
    if (scores['fk']!=scores[choices[0]] or scores['ff2']!=scores[choices[1]]
            or len({scores[k]['paid'] for k in ('fk','split','matched')})!=1):
        raise ArithmeticError('different treatment')
    uncommon = rare(seed,p,sheet,NAMES)
    compact = {k:[v['paid'],v['own'],v['missing'],*v['regular'][:2],*v['change'][:2],
                  *uncommon[k][0],*uncommon[k][1]] for k,v in scores.items()}
    return dict(seed=seed,group=g,profile=p,choices=choices,proof=sheet[-1],scores=compact)


def exam(head,seeds=TEST):
    old,_ = fa.fit()
    extra,_ = fe.fit()
    prior,price = controls()
    rows = []
    for seed in seeds:
        for group in fa.TEACHING:
            parent,state,binding = fa.history(group,seed)
            base = pin(parent.pack())
            for p in fa.PROFILES:
                rows.append(compare(head,old,extra,prior,seed,group,p,parent,state))
            if pin(parent.pack())!=base:
                raise ArithmeticError('changed parent')
    return dict(ff2_units=price,rows=rows,head=pin(head.pack()))


def summary(rows,seeds):
    def net(r,k):
        s = r['scores'][k]
        return s[3]-4*s[4]
    means = {k:sum(net(r,k) for r in rows)/len(rows) for k in NAMES}
    wins = {}
    for other in NAMES[1:]:
        d = [sum(net(r,'fk')-net(r,other) for r in rows if r['seed']==s) for s in seeds]
        wins[other] = [sum(x>0 for x in d),d.count(0),sum(x<0 for x in d)]
    return dict(means=means,wins=wins,passed=all(means['fk']>means[k] and wins[k][0]>wins[k][2]
                                                for k in ('split','matched')))


def run():
    old,meta = fa.fit()
    extra,training = fe.fit()
    learner,records,restarts = learn(old,extra)
    raw = learner.head().pack()
    result = child('exam',dict(head=raw.decode(),anchor=pin(raw)))
    if result['head']!=pin(raw):
        raise ArithmeticError('wrong serving head')
    return dict(schema='vw-fk-study-1',published=0,base=meta,initiative=training,training=records,
                restarts=restarts,checkpoint_bytes=len(learner.pack()),head_bytes=len(raw),
                weights=learner.head().weights,**result,**summary(result['rows'],TEST))


if __name__=='__main__':
    if len(sys.argv)==1:
        output = run()
    elif sys.argv[1]=='restart':
        payload = json.load(sys.stdin)
        state = Learner.unpack(payload['state'].encode(),payload['anchor'])
        raw = deliver(state,payload['queue']).pack()
        output = dict(state=raw.decode(),anchor=pin(raw))
    elif sys.argv[1]=='exam':
        payload = json.load(sys.stdin)
        output = exam(Head.unpack(payload['head'].encode(),payload['anchor']))
    else:
        raise ValueError('unknown stage')
    print(encode(output).decode())
