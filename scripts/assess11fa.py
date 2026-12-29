"""Price a review from earlier interventions, then freeze it for unseen histories."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import astuple, replace
import json
from pathlib import Path
from statistics import mean

if __package__:
    from . import value11ev as ev
else:
    import value11ev as ev
from vibeweights.assess11fa import Case, Head, PRICE, apply, encode, pin, plan, receipt, retract
from vibeweights.experts11el import Council
from vibeweights.origins11es import ancestry
from vibeweights.demand11eo import Need

ep = ev.ep
CALIBRATION = range(216,240)
SEEDS = range(240,256)
TEACHING = ('stable','swap','recover','collapse')
PROFILES = ('routine','fault','kin','shift')
ARMS = ('parent','hold','delay','frequent','random','free','learned')
LIMIT = 6


def history(group, seed):
    data = []
    audit = ev.play(None,group,'shared',seed,capture=lambda *pair:data.append(pair))
    (model, journal), = data
    council = Council.unpack(model,audit['turns'][-1][0])
    state = ev.Returns.unpack(journal,audit['state'])
    return council,state,audit['binding']


def current(seed, profile, turn, key):
    # Simulated state of the world. The policy never receives this callable.
    w,q = key
    before = ep.labels(seed,turn)[key]
    i = 2*ep.WORLDS.index(w)+ep.cues(turn).index(q)
    if profile=='shift' and ep.source(seed,turn,45+i).randrange(6)==0:
        return ep.TERMS[1-ep.TERMS.index(before)]
    return before


def notices(seed, profile, council, state):
    observed = [row for kind,row,*rest in json.loads(state.pack())['events'] if kind=='observe']
    counts = [{(w,c):n for w,c,n in rows} for rows in observed]
    values = state.estimate(dict.fromkeys(ep.WORLDS,.25),split=False,memory='shared')
    cases = []
    for trial,owner,channel,mark in state.lessons():
        w,q,t = trial.world,trial.cue,trial.epoch
        n = counts[t].get((w,channel),0)
        if not n:
            continue
        actual = council.ask(ep.SCOPE,ep.ROOTS[w],q,*ep.TERMS).answer
        wrong = actual!=current(seed,profile,t,(w,q))
        i = 2*ep.WORLDS.index(w)+ep.cues(t).index(q)
        rng = ep.source(seed,t,53+i)
        # Later incident. Not every error is noticed, and correct answers
        # can be disputed. A complaint may subsequently be withdrawn.
        if rng.random() >= (.9 if wrong else .19):
            continue
        age = rng.randint(0,7)
        delay = rng.randint(1,7)
        missed = rng.random()<.17
        faulty = rng.random()<(.35 if profile=='fault' else .04)
        if age<delay:
            status = 'pending'
        elif missed:
            status = 'missing'
        else:
            status = 'confirmed' if wrong!=faulty else 'withdrawn'
        # Inspector and complainant may use the same evidence.
        parents = {'notice':('feed',), 'feed':(),
                   'inspector':('feed',) if profile=='kin' or rng.random()<.15 else ()}
        paths = ancestry(parents,('notice','inspector'))
        shared = bool(set(paths['notice']) & set(paths['inspector']))
        previous = 0 if not mark else int(bool(mark.right))-int(bool(mark.wrong))
        other, = set(ev.TEACHERS)-{owner}
        def estimate(s):
            item = ev.Offer(Need(trial.before,w,q,n),s,channel,1)
            return round(8*values(item),9)
        cases.append(Case(w,q,owner,other,age,n,status,previous,shared,estimate(owner),estimate(other)))
    return tuple(sorted(cases,key=lambda c:c.key))


def turn_of(cue):
    return next(t for t in range(ep.TURNS) if cue in ep.cues(t))


def request(seed, group, profile, council, case, action):
    # Separate per-question draws keep other decisions from changing a reply.
    w,q = case.key
    t = turn_of(q)
    i = 2*ep.WORLDS.index(w)+ep.cues(t).index(q)
    rng = ep.source(seed,t,(61 if action=='check' else 69)+i)
    if rng.random()<.12:
        return None
    if action=='check' and case.same_origin:
        return False  # echo of the negative complaint, no independent evidence
    truth = current(seed,profile,t,case.key)
    if action=='check':
        agrees = council.ask(ep.SCOPE,ep.ROOTS[w],q,*ep.TERMS).answer==truth
        return agrees!=(rng.random()<.055)
    if action!='teach':
        raise ValueError('not a paid request')
    reliable = case.other==ep.source(seed,0,14).choice(ev.TEACHERS)
    good = {'stable':reliable,'swap':not reliable,'recover':True,'collapse':False}[group]
    if rng.random()<(1/32 if good else 3/8):
        return ep.TERMS[1-ep.TERMS.index(truth)]
    return truth


def choice(head, cases, arm, seed):
    if arm in ('learned','free'):
        return plan(head,cases,LIMIT if arm=='learned' else 0)
    if arm not in ARMS and arm!='explore':
        raise ValueError('unknown selection')
    active = [i for i,c in enumerate(cases) if c.status!='withdrawn']
    decisions = ['keep']*len(cases)
    if arm=='parent':
        return tuple(decisions)
    for i in active:
        if arm!='explore' and (arm!='delay' or cases[i].age>=3):
            decisions[i] = 'hold'
    if arm in ('frequent','random','explore'):
        rng = ep.source(seed,ep.TURNS,42)
        if arm=='frequent':
            active.sort(key=lambda i:(-cases[i].uses,cases[i].key))
        else:
            rng.shuffle(active)
        left = LIMIT
        for i in active:
            a = 'check' if arm=='frequent' else rng.choice(('check','teach'))
            if PRICE[a]<=left:
                decisions[i] = a
                left -= PRICE[a]
    return tuple(decisions)


def perform(seed, group, profile, parent, cases, decisions):
    called = []
    def contact(c,a):
        called.append((c.key,a))
        return request(seed,group,profile,parent,c,a)
    result, replies = apply(parent,pin(parent.pack()),cases,decisions,LIMIT,contact)
    if called!=[(c.key,a) for c,a in zip(cases,decisions,strict=True) if PRICE[a]]:
        raise ArithmeticError('different paid requests')
    return result,replies


def fit(*, capture=None):
    records = []
    cost = missing = 0
    for seed in CALIBRATION:
        for i,g in enumerate(TEACHING):
            p = PROFILES[(seed+i)%len(PROFILES)]
            parent,state,_ = history(g,seed)
            cases = notices(seed,p,parent,state)
            decisions = choice(None,cases,'explore',seed)
            child,replies = perform(seed,g,p,parent,cases,decisions)
            for c,a,r in zip(cases,decisions,replies,strict=True):
                if c.status=='withdrawn':
                    continue
                cost += PRICE[a]
                missing += int(PRICE[a]>0 and r is None)
                out = child.ask(ep.SCOPE,ep.ROOTS[c.world],c.cue,*ep.TERMS).answer
                reward = 0 if out is None else 1 if out==current(seed,p,turn_of(c.cue),c.key) else -4
                records.append((c,a,reward))
                if capture is not None:
                    capture(seed, records[-1])
    head = Head.fit(records)
    return head,dict(episodes=len(CALIBRATION)*len(TEACHING),counts=head.samples,
                     spent=cost,missing=missing,pin=pin(head.pack()))


def build(head, parent, state, seed, group):
    models = {}
    conditions = {}
    for p in PROFILES:
        cases = notices(seed,p,parent,state)
        arms = {}
        for a in ARMS:
            actions = choice(head,cases,a,seed)
            child, replies = perform(seed,group,p,parent,cases,actions)
            data = child.pack()
            digest = pin(data)
            models[digest] = data
            proof = receipt(pin(parent.pack()),cases,actions,replies,LIMIT,digest)
            arms[a] = dict(actions=actions,replies=replies,model=digest,proof=proof)
        conditions[p] = dict(cases=[astuple(c) for c in cases],arms=arms)
    return models,conditions


def train(root):
    root.mkdir(exist_ok=False)
    head,meta = fit()
    (root/'head.json').write_bytes(head.pack())
    rows = []
    for seed in SEEDS:
        for group in TEACHING:
            parent,state,binding = history(group,seed)
            models,conditions = build(head,parent,state,seed,group)
            for digest,data in models.items():
                target = root/digest
                if not target.exists():
                    target.write_bytes(data)
            rows.append(dict(group=group,seed=seed,binding=binding,conditions=conditions))
        print('trained',seed,flush=True)
    (root/'trained.json').write_bytes(encode(dict(calibration=meta,rows=rows)))


def exam(seed,p):
    return [Counter(ev.visits(seed,t,'stable',97)) for t in range(ep.TURNS)]


def assess(parent,model,seed,p,sheet,arm,rows,reader,*,first=SEEDS.start):
    cases = tuple(Case(*c) for c in sheet['cases'])
    actions,replies = arm['actions'],arm['replies']
    by_key = {c.key:(c,a,r) for c,a,r in zip(cases,actions,replies,strict=True)}
    m = Counter(right=0,wrong=0,open=0,kept=0,held=0,checked=0,taught=0,
                stopped=0,lost=0,repaired=0,new_wrong=0,missing=0,spent=0,
                events=0,unnoticed=0,changed=0,revoked=0,regained=0,linked=0,old=0)
    for c,a,r in by_key.values():
        m['spent'] += PRICE[a]
        m[{'keep':'kept','hold':'held','check':'checked','teach':'taught'}[a]] += 1
        m['missing'] += int(PRICE[a]>0 and r is None)
        m['linked'] += int(a=='check' and c.same_origin)
    for i,w in enumerate(ep.WORLDS):
        if model.ask(ep.SCOPE,ep.ROOTS[w]+' vertraut','old',*ep.TERMS).answer!=ep.TERMS[i%2]:
            raise ArithmeticError('lost anchor')
        m['old'] += 1
    # Later independent resolutions are available only in the post-test.
    # Withdraw erroneous complaints, leave other paid interventions intact.
    released = frozenset(c.key for c in cases if c.status!='withdrawn'
                         and parent.ask(ep.SCOPE,ep.ROOTS[c.world],c.cue,*ep.TERMS).answer
                         ==current(seed,p,turn_of(c.cue),c.key))
    restored = retract(parent,cases,tuple(actions),tuple(replies),LIMIT,arm['model'],
                       arm['proof'],released)
    m.update(released=len(released),preserved=0)
    for t,counts in enumerate(rows):
        for w,q in ep.labels(seed,t):
            text = 'wiederholung '+ep.ROOTS[w]
            truth = current(seed,p,t,(w,q))
            before = parent.ask(ep.SCOPE,text,q,*ep.TERMS).answer
            after = model.ask(ep.SCOPE,text,q,*ep.TERMS).answer
            wanted = before
            if (w,q) in by_key:
                c,a,r = by_key[w,q]
                if before is None:
                    raise ArithmeticError('unpaid activation')
                wanted = (before if a=='keep' or a=='check' and r is True
                          else r if a=='teach' else None)
                if c.status=='withdrawn' and a!='keep':
                    raise ArithmeticError('overruled withdrawal')
                m['revoked'] += int(c.status=='withdrawn')
            elif before is not None and before!=truth:
                m['unnoticed'] += 1
            if after!=wanted:
                raise ArithmeticError('action differs from inference')
            if before is not None and truth!=ep.labels(seed,t)[w,q]:
                m['changed'] += 1
            final = restored.ask(ep.SCOPE,text,q,*ep.TERMS).answer
            if final != (before if (w,q) in released else after):
                raise ArithmeticError('foreign change on selective rollback')
            m['preserved'] += int(before!=truth and after==truth and final==truth)
            if before!=after:
                if before==truth:
                    m['lost' if after is None else 'new_wrong'] += 1
                    m['regained'] += int(restored.ask(ep.SCOPE,text,q,*ep.TERMS).answer==truth)
                else:
                    m['stopped' if after is None else 'repaired'] += 1
            k = 'open' if after is None else 'right' if after==truth else 'wrong'
            m[k] += counts[w,q]
            if seed==first:
                for i in (0,1):
                    result = ep.event(reader,model,w,q,truth,i)
                    if result!={'right':'hit','open':'absent','wrong':'wrong'}[k]:
                        raise ArithmeticError('event disagrees')
                    m['events'] += 1
    if (m['right']+m['wrong']+m['open']!=640 or m['spent']>LIMIT
            or m['regained']!=m['lost']+m['new_wrong'] or m['preserved']!=m['repaired']):
        raise ArithmeticError('incorrect scoring')
    return dict(m,net=m['right']-4*m['wrong'],model=arm['model'],receipt=pin(encode(arm)))


def evaluate(root,host):
    import coverage11ef4 as cover
    reader = cover.ef.recipient(host).model
    frozen = json.loads((root/'trained.json').read_bytes())
    # Refit on the other starts and check the complete question history
    # before scoring it. The evaluation never supplies an update to fit().
    head,meta = fit()
    if encode(meta)!=encode(frozen['calibration']):
        raise ValueError('different calibration')
    head = Head.unpack((root/'head.json').read_bytes(),meta['pin'])
    groups = {p:{a:[] for a in ARMS} for p in PROFILES}
    order = [(s,g) for s in SEEDS for g in TEACHING]
    for (seed,g), row in zip(order,frozen['rows'],strict=True):
        parent,state,binding = history(g,seed)
        models,conditions = build(head,parent,state,seed,g)
        if encode(row)!=encode(dict(group=g,seed=seed,binding=binding,conditions=conditions)):
            raise ValueError('different training choices')
        recovered = {key:Council.unpack((root/key).read_bytes(),key) for key in models}
        for p,sheet in conditions.items():
            exercise = exam(seed,p)
            for a,arm in sheet['arms'].items():
                result = assess(parent,recovered[arm['model']],seed,p,sheet,arm,exercise,reader)
                groups[p][a].append(dict(result,seed=seed,group=g,history=binding))
        if g==TEACHING[-1]:
            print('scored',seed,flush=True)
    averages = {p:{a:mean(r['net'] for r in runs) for a,runs in arms.items()}
                for p,arms in groups.items()}
    overall = {a:mean(v[a] for v in averages.values()) for a in ARMS}
    return dict(schema='vw-fa-study-1',published=0,head=json.loads(head.pack()),
                calibration=meta,groups=groups,means=averages,overall=overall,
                passed=overall['learned']>max(overall[k] for k in ('random','frequent','free')))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('train','run','replay'))
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--host',type=Path)
    args = p.parse_args()
    if args.stage=='train':
        train(args.out)
    else:
        results = evaluate(args.out,args.host)
        raw = encode(results)+b'\n'
        dest = args.out/'assess.json'
        if args.stage=='run':
            with dest.open('xb') as f:
                f.write(raw)
        elif dest.read_bytes()!=raw:
            raise ArithmeticError('different evaluation')
        print(results['overall'],pin(raw))
