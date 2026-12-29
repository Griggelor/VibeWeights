"""Joint versus sequential spending. All choices precede requests and exams."""
from collections import Counter

from statistics import mean

from vibeweights.assess11fa import PRICE, encode, pin, receipt
from vibeweights.confidence11fa2 import conserve
from vibeweights.experts11el import Council
from vibeweights.shared11ff import shared

if __package__:
    from . import initiative11fe as fe
else:
    import initiative11fe as fe

fa = fe.fa
ep = fa.ep
SEEDS = range(288,304)
ARMS = ('fa2','fe','previous','split','sequential','joint','masked')
BUDGET = 6


def choices(old, head, cases, options, seed):
    baseline = conserve(old,cases,BUDGET)
    taken = frozenset(c.key for c in cases)
    def remaining(prior, limit, mode):
        chosen = fe.choose(mode,head,options,taken,limit,seed)
        keys = {o.case.key for o in chosen}
        return prior+tuple('check' if o.case.key in keys else 'keep' for o in options)
    balance = BUDGET-sum(map(PRICE.get,baseline))
    seq = shared(old,head,cases,(),BUDGET)
    return dict(fa2=remaining(baseline,0,'stop'),fe=remaining(baseline,balance,'initiative'),
                previous=remaining(baseline,balance,'previous'),
                split=remaining(shared(old,head,cases,(),4),2,'initiative'),
                sequential=remaining(seq,BUDGET-sum(map(PRICE.get,seq)),'initiative'),
                joint=shared(old,head,cases,options,BUDGET),
                masked=shared(old,head,cases,options,BUDGET,masked=True))


def freeze(seed, group, profile, parent, state, old, head, *, planner=choices, names=ARMS):
    notices = fa.notices(seed,profile,parent,state)
    options = fe.pool(state,frozenset(c.key for c in notices))
    n = len(notices)
    cases = notices+tuple(o.case for o in options)
    plans = planner(old,head,notices,options,seed)
    if set(plans)!=set(names):
        raise ArithmeticError('incomplete controls')
    models = {}
    basis = pin(parent.pack())
    for name in names:
        decisions = plans[name]
        if (any(a not in ('keep','check') for a in decisions[n:])
                or any(c.same_origin and a=='check' for c,a in zip(cases,decisions,strict=True))):
            raise ArithmeticError('unavailable action')
        result,replies = fa.perform(seed,group,profile,parent,cases,decisions)
        raw = result.pack()
        key = pin(raw)
        proof = receipt(basis,cases,decisions,replies,BUDGET,key)
        models[name] = raw,key,decisions,replies,proof
    return cases,n,models,pin(encode([seed,group,profile,n,[models[k][-1] for k in names]]))


def evaluate(seed,group,profile,parent,sheet,*,names=ARMS):
    cases,n,models,stamp = sheet
    if (set(models)!=set(names) or type(n) is not int or not 0<=n<=len(cases)
            or stamp!=pin(encode([seed,group,profile,n,[models[k][-1] for k in names]]))):
        raise ValueError('different allocation')
    tests = [fa.exam(seed,profile),[Counter(fa.ev.visits(seed,t,'both',97)) for t in range(ep.TURNS)]]
    samples = []
    for t in range(ep.TURNS):
        for k in ep.labels(seed,t):
            w,q = k
            args = (ep.SCOPE, 'wiederholung '+ep.ROOTS[w], q, *ep.TERMS)
            samples.append((k,args,parent.ask(*args).answer,fa.current(seed,profile,t,k),
                            tuple(rows[t][k] for rows in tests)))
    scores = {}
    basis = pin(parent.pack())
    seen = {}
    for name in names:
        raw,key,actions,replies,proof = models[name]
        if receipt(basis,cases,actions,replies,BUDGET,key)!=proof:
            raise ValueError('changed action or reply')
        model = Council.unpack(raw,key)
        by_key = {c.key:(a,r) for c,a,r in zip(cases,actions,replies,strict=True)}
        if len(by_key)!=len(cases):
            raise ArithmeticError('duplicate')
        for k,(a,r) in by_key.items():
            if seen.setdefault((k,a),r)!=r:
                raise ArithmeticError('unequal teacher replies')
        paid = sum(PRICE[a] for a in actions)
        if paid>BUDGET:
            raise ArithmeticError('over budget')
        for i,w in enumerate(ep.WORLDS):
            if model.ask(ep.SCOPE,ep.ROOTS[w]+' vertraut','old',*ep.TERMS).answer!=ep.TERMS[i%2]:
                raise ArithmeticError('old answer lost')
        counts = [[0,0,0],[0,0,0]]
        for k,args,before,truth,freq in samples:
            a,r = by_key.get(k,('keep',None))
            expected = before if a=='keep' or a=='check' and r is True else r if a=='teach' else None
            answer = model.ask(*args).answer
            if answer!=expected or (k in by_key and before is None):
                raise ArithmeticError('unpaid change')
            slot = 2 if answer is None else int(answer!=truth)
            for row,uses in zip(counts,freq,strict=True):
                row[slot] += uses
        if any(sum(row)!=640 for row in counts):
            raise ArithmeticError('missing applications')
        scores[name] = dict(regular=counts[0],change=counts[1],paid=paid,
                            missing=sum(PRICE[a]>0 and r is None for a,r in by_key.values()),
                            own=actions[n:].count('check'),teach=actions[:n].count('teach'),
                            verify=actions[:n].count('check'),model=key,proof=proof)
    return scores


def run():
    old, meta = fa.fit()
    head, calibration = fe.fit()
    rows = []
    for seed in SEEDS:
        for group in fa.TEACHING:
            parent,state,binding = fa.history(group,seed)
            frozen = {p:freeze(seed,group,p,parent,state,old,head) for p in fa.PROFILES}
            for p,sheet in frozen.items():
                scores = evaluate(seed,group,p,parent,sheet)
                rows.append(dict(seed=seed,group=group,profile=p,parent=binding,stamp=sheet[-1],arms=scores))
    net = {a:mean(r['arms'][a]['regular'][0]-4*r['arms'][a]['regular'][1] for r in rows) for a in ARMS}
    return dict(schema='vw-ff-1',published=0,base=meta,initiative=calibration,rows=rows,
                net=net,passed=net['joint']>max(net[k] for k in ARMS[:5]))


if __name__=='__main__':
    print(encode(run()).decode())
