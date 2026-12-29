"""Use the unspent FA2 budget to inspect answered questions without complaints."""
from collections import Counter
from dataclasses import astuple
import json

from vibeweights.assess11fa import Case, PRICE, encode, pin
from vibeweights.confidence11fa2 import conserve
from vibeweights.experts11el import Council
from vibeweights.initiative11fe import Initiative, Opportunity

if __package__:
    from . import assess11fa as fa
else:
    import assess11fa as fa


SEEDS = range(272, 288)
ARMS = ('stop', 'random', 'demand', 'previous', 'initiative')


def pool(state, excluded):
    ev, ep = fa.ev, fa.ep
    counts = [{(w,c):n for w,c,n in rows} for kind,rows,*_ in json.loads(state.pack())['events']
              if kind=='observe']
    values = state.estimate(dict.fromkeys(ep.WORLDS,.25), split=False, memory='shared')
    result = []
    for trial,owner,channel,mark in state.lessons():
        w,q,t = trial.world,trial.cue,trial.epoch
        if (w,q) in excluded:
            continue
        n = counts[t].get((w, channel),0)
        other, = set(ev.TEACHERS)-{owner}
        previous = 0 if not mark else int(bool(mark.right))-int(bool(mark.wrong))
        def estimate(s):
            item = ev.Offer(fa.Need(trial.before,w,q,max(1,n)),s,channel,1)
            return round(8*values(item),9)
        c = Case(w,q,owner,other,ep.TURNS-t,max(1,n),'pending',previous,False,
                 estimate(owner),estimate(other))
        result.append(Opportunity(c,n,mark.revision if mark else 0))
    return tuple(sorted(result, key=lambda x:x.case.key))


def choose(name, head, options, excluded, budget, seed):
    if name == 'stop':
        return ()
    if name == 'initiative':
        return head.choose(options,budget,excluded=excluded)
    order = [o for o in options if o.case.key not in excluded]
    if name == 'random':
        fa.ep.source(seed,fa.ep.TURNS,85).shuffle(order)
    elif name in ('demand','previous'):
        order.sort(key=lambda o:(o.case.previous if name=='previous' else 0,-o.demand,o.case.key))
    else:
        raise ValueError('unknown control')
    return tuple(order[:budget])


def check(seed, group, profile, parent, selected, excluded, budget):
    if len(selected)>budget or any(o.case.key in excluded for o in selected):
        raise ArithmeticError('ineligible question')
    return fa.perform(seed,group,profile,parent,tuple(o.case for o in selected),
                      ('check',)*len(selected))


def right(council, c, seed, profile):
    ep = fa.ep
    old = council.ask(ep.SCOPE,ep.ROOTS[c.world],c.cue,*ep.TERMS).answer
    if old is None:
        raise ArithmeticError('cannot audit missing answer')
    return old == fa.current(seed,profile,fa.turn_of(c.cue),c.key)


def fit():
    records = []
    missing = 0
    for seed in fa.CALIBRATION:
        for i,group in enumerate(fa.TEACHING):
            p = fa.PROFILES[(seed+i)%len(fa.PROFILES)]
            parent,state,_ = fa.history(group,seed)
            excluded = frozenset(c.key for c in fa.notices(seed,p,parent,state))
            selected = choose('random',None,pool(state,excluded),excluded,fa.LIMIT,seed)
            _, replies = check(seed,group,p,parent,selected,excluded,fa.LIMIT)
            for o,reply in zip(selected,replies,strict=True):
                gain = 0 if reply is True else -1 if right(parent,o.case,seed,p) else 4
                missing += int(reply is None)
                records.append((o,gain))
    head = Initiative.fit(records)
    return head, dict(weights=head.weights, missing=missing, spent=len(records),
                      gains=Counter(g for _,g in records))


def freeze(seed, group, p, parent, state, old, head):
    notices = fa.notices(seed,p,parent,state)
    prior = conserve(old,notices,fa.LIMIT)
    base,_ = fa.perform(seed,group,p,parent,notices,prior)
    left = fa.LIMIT-sum(PRICE[a] for a in prior)
    excluded = frozenset(c.key for c in notices)
    options = pool(state,excluded)
    arms = {}
    for name in ARMS:
        selected = choose(name,head,options,excluded,left,seed)
        result,replies = check(seed,group,p,base,selected,excluded,left)
        raw = result.pack()
        arms[name] = (raw,pin(raw),tuple(o.case.key for o in selected),replies)
    if base.pack()!=arms['stop'][0]:
        raise ArithmeticError('changed original')
    return arms, options, left, record(seed, group, p, arms, options, left)


def record(seed, group, profile, arms, options, left):
    # The host retains this digest from freeze(), independently of the
    # mutable score inputs. Council.unpack checks the actual model bytes.
    return pin(encode(['vw-fe-trial-1', seed, group, profile, left,
                       [astuple(o) for o in options],
                       {name:trial[1:] for name,trial in arms.items()}]))


def score(seed, group, profile, arms, options, left, expected_record):
    if (set(arms)!=set(ARMS)
            or record(seed,group,profile,arms,options,left)!=expected_record):
        raise ValueError('different frozen trial')
    ep = fa.ep
    counts = fa.exam(seed, profile)
    base = Council.unpack(*arms['stop'][:2])
    available = {x.case.key for x in options}
    totals = {}
    for name,(raw,expected,keys,replies) in arms.items():
        council = Council.unpack(raw,expected)
        purchased = dict(zip(keys,replies,strict=True))
        if len(purchased)!=len(keys) or not purchased.keys()<=available or len(keys)>left:
            raise ArithmeticError('invalid check ledger')
        row = Counter(right=0, wrong=0, open=0, caught=0, lost=0, missed=0, old=0,
                      paid=len(keys), missing=replies.count(None))
        for i,w in enumerate(ep.WORLDS):
            if council.ask(ep.SCOPE,ep.ROOTS[w]+' vertraut','old',*ep.TERMS).answer!=ep.TERMS[i%2]:
                raise ArithmeticError('anchor changed')
            row['old'] += 1
        for t,visits in enumerate(counts):
            for w,q in ep.labels(seed,t):
                args = (ep.SCOPE,'wiederholung '+ep.ROOTS[w],q,*ep.TERMS)
                k, n = (w,q), visits[w,q]
                before = base.ask(*args).answer
                after = council.ask(*args).answer
                if k in available and before is None:
                    raise ArithmeticError('unanswered audit candidate')
                if after != (before if purchased.get(k,True) is True else None):
                    raise ArithmeticError('change outside selected checks')
                truth = fa.current(seed,profile,t,k)
                if after!=before:
                    row['lost' if before==truth else 'caught'] += n
                if k in available and after is not None and after!=truth:
                    row['missed'] += n
                row['open' if after is None else 'right' if after==truth else 'wrong'] += n
        if row['right']+row['open']+row['wrong']!=640:
            raise ArithmeticError('incorrect use count')
        totals[name] = dict(row,net=row['right']-4*row['wrong'],model=expected,
                            questions=pin(encode([keys,replies])))
    return totals


def run():
    old, meta = fa.fit()
    head, calibration = fit()
    rows = []
    for seed in SEEDS:
        for g in fa.TEACHING:
            parent,state,binding = fa.history(g,seed)
            frozen = {p:freeze(seed,g,p,parent,state,old,head) for p in fa.PROFILES}
            for p,(arms,options,left,expected) in frozen.items():
                values = score(seed,g,p,arms,options,left,expected)
                rows.append(dict(seed=seed,group=g,profile=p,binding=binding,
                                 available=len(options),prior=fa.LIMIT-left,arms=values))
    means = {a:sum(r['arms'][a]['net'] for r in rows)/len(rows) for a in ARMS}
    return dict(schema='vw-fe-1',published=0,base=meta,calibration=calibration,rows=rows,
                means=means,passed=means['initiative']>max(means[a] for a in ARMS[:-1]))


if __name__ == '__main__':
    print(encode(run()).decode())
