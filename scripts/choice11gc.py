"""One executed learning path, then paired policy evaluation in a new interpreter."""
from collections import Counter
from pathlib import Path
from random import Random
import json
import sys

from vibeweights.assess11fa import PRICE, encode, pin, receipt
from vibeweights.choice11gc import Audit, Head, School, decide, validate
from vibeweights.demand11fr import direct, finish
from vibeweights.reallocate11fy import Window, tranche
if __package__:
    from . import reallocate11fy as fy
else:
    import reallocate11fy as fy

fr = fy.fr
TRAIN = range(704,752)
TEST = range(752,784)
KINDS = ('stable','small','brief','repeat')
FILE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/choice11gc/model11gc.json'


def traffic(seed, j, kind):
    """Only the simulator sees kind, onset, duration and the future stream."""
    if kind not in KINDS:
        raise ValueError('unknown distribution')
    rng = Random(f'GC-stream-{seed}-{j}')
    onset = rng.randint(4,9)
    layout = fr.ep.source(seed,0,12)
    order = list(fr.ep.WORLDS)
    layout.shuffle(order)
    preferred = {w:layout.randrange(2) for w in order}
    def blocks():
        for t in range(20):
            offset = t-onset
            share = {'stable':0.,'small':.2*int(offset>=0),'brief':int(0<=offset<2),
                     'repeat':int(offset>=0 and offset%6<3)}[kind]
            events = []
            for _ in range(32):
                flip = rng.random() < share
                w = rng.choices(order,[1,2,5,10] if flip else [10,5,2,1])[0]
                channel = preferred[w] ^ flip ^ (rng.random()>=.8)
                events.append((w,fr.ep.cues(rng.randrange(fr.ep.TURNS))[channel]))
            yield tuple(events)
    return blocks()


def cases(seeds):
    for seed in seeds:
        order = list(KINDS)*4
        Random('GC-layout-'+str(seed)).shuffle(order)
        for i,g in enumerate(fr.fa.TEACHING):
            parent,state,_ = fr.fa.history(g,seed)
            for k,p in enumerate(fr.fa.PROFILES):
                j = 4*i+k
                arrival = Random(f'GC-date-{seed}-{j}').randint(6,14)
                yield seed,j,g,p,parent,state,order[j],arrival


def setup(models,seed,p,parent,state):
    old,extra,head,_ = models
    reports,options = fr.fk.inputs(seed,p,parent,state)
    split,capped = fr.fk.offers(old,extra,reports,options)
    joint = fr.fk.equal_spend(split,capped)
    plan = split if head.choose(reports,options,split,joint)=='split' else joint
    offers = direct(old,extra,reports,options)
    topics = tuple(fr.topic(o.case.key) for o in offers)
    window = Window(fr.prior(state))
    first,left = tranche(offers,topics,window.before,plan)
    validate(offers,first,plan,left,exact=True)
    return offers,topics,window,first,left,plan,len(reports)


def demand(window,block):
    counts = Counter(fr.topic(k) for k in block)
    window.observe(window.monitor.clock,tuple(counts[i] for i in range(len(fr.TOPICS))))


def read(stream):
    return tuple(fr.read_block(stream,None))


def order(offers,topics,window,first,left,plan,rng):
    # Draw once. The exploratory arm buys a random affordable subset, including
    # low-priority actions that never occur in the initial FK proposal.
    arm = rng.choice(('stop','list','periods','explore','explore'))
    if arm=='stop':
        return arm,first
    if arm=='list':
        return arm,plan
    if arm=='periods':
        return arm,finish(offers,topics,window.monitor.estimate(),first,left)
    actions = list(first)
    available = [i for i,o in enumerate(offers) if o.gains and not PRICE[first[i]]]
    rng.shuffle(available)
    for i in available:
        options = [a for a,_ in offers[i].gains if PRICE[a]<=left]
        if options:
            actions[i] = rng.choice(options)
            left -= PRICE[actions[i]]
        if not left:
            break
    return arm,tuple(actions)


def learn_one(school,models,seed,j,g,p,parent,state,kind,arrival):
    offers,topics,window,first,left,plan,n = setup(models,seed,p,parent,state)
    pool = tuple(o.case for o in offers)
    budget = sum(map(PRICE.get,plan))
    stream = iter(traffic(seed,j,kind))
    calls = {}
    def contact(c,a):
        if c.key in calls:
            raise ArithmeticError('second contact for same item')
        calls[c.key] = a
        return fr.fa.request(seed,g,p,parent,c,a)
    branch = fr.Branch(parent,pool,budget,contact)
    branch.buy(first)
    at = arrival if Random(f'GC-when-{seed}-{j}').randrange(2) else 0
    for _ in range(at):
        demand(window,read(stream))
    arm,selected = order(offers,topics,window,first,left,plan,Random(f'GC-order-{seed}-{j}'))
    validate(offers,first,selected,left)
    branch.buy(selected)
    branch.verify()
    responses = tuple(branch.replies.get(c.key) for c in pool)
    proof = receipt(branch.base,pool,branch.actions,responses,budget,pin(branch.model.pack()))
    outputs = tuple(fr.answer(branch.model,c.key) for c in pool)
    ticket = school.open(proof,offers,n,branch.actions,outputs)
    used = Counter(k for _ in range(at,20) for k in read(stream))
    if next(stream,None) is not None:
        raise ValueError('extra applications')
    rng = Random(f'GC-audit-{seed}-{j}')
    reports = []
    exposed = 0
    for i,key,a,y,_ in ticket.items:
        if not used[key]:
            continue
        exposed += 1
        if rng.randrange(4)==0:
            continue
        # No inspection of an unserved alternative or an unanswered item.
        correct = None if y is None else y==fr.fa.current(seed,p,fr.fa.turn_of(key[1]),key)
        reports.append(Audit(ticket.key,i,key,a,y,correct))
    paid = sum(map(PRICE.get,selected))
    if calls!=fy.prices(pool,selected) or paid!=sum(map(PRICE.get,calls.values())):
        raise ArithmeticError('mismatched payment')
    return ticket.key,tuple(reports),[arm,at,paid,budget,len(ticket.items),exposed,len(reports)]


def starts(seeds,allowed):
    result = tuple(seeds)
    if (not result or any(type(i) is not int or i not in allowed for i in result)
            or len(set(result))!=len(result)):
        raise ValueError('repeated or out-of-range start')
    return result


def train(seeds=TRAIN):
    seeds = starts(seeds,TRAIN)
    school = School()
    previous = None
    models = fr.fit.load()
    rows,proofs = [],[]
    for args in cases(seeds):
        key,records,row = learn_one(school,models,*args)
        if previous is not None:
            school.settle(*previous)
        previous = key,records
        rows.append(row)
        proofs.append(key)
    school.close()
    if previous is not None:
        school.settle(*previous)
    heads,stats = school.fit()
    return dict(schema='vw-gc-training-1',source=fr.fit.DIGEST,
                heads=[a.pack().decode() for a in heads],stats=stats,
                training=rows,receipts=pin(encode(proofs)))


# Frozen estimates only. Examination does not rebuild or receive instruction.
EXACT = ('equal','list','periods','simple','predict','gated','total','latest','shuffled')
FREE = ('learned','direct','stop','rotate','no_fee')
ARMS = FREE + EXACT
FIELDS = fr.FIELDS+('effect','different','gained','displaced')


DIGEST = '4c03e69b8751fd90ca34632e99904421c21b6d0c840f6372e0dde75b0d0e4ea9'


def load():
    raw = FILE.read_bytes()
    if pin(raw)!=DIGEST:
        raise ValueError('wrong learned artifact')
    obj = json.loads(raw)
    if obj['schema']!='vw-gc-heads-1' or len(obj['heads'])!=2:
        raise ValueError('invalid model')
    return tuple(Head.unpack(s.encode(),pin(s.encode())) for s in obj['heads'])


def choices(heads,predictor,offers,topics,window,first,left,plan,n):
    # This function gets neither a teacher API nor the application stream.
    validate(offers,first,plan,left,exact=True)
    clock = window.monitor.clock
    if not 0<=clock<20:
        raise ValueError('closed episode')
    remaining = (20-clock)*32/fr.ep.TURNS
    post = window.monitor.estimate()
    prediction = predictor.estimate(window) if clock else window.before
    def forced(o,d):
        return finish(o,topics,d,first,left)
    def voluntary(o,fee=1):
        return decide(o,topics,prediction,first,left,remaining,fee=fee)
    normal,control = (head.adjust(offers,n) for head in heads)
    periods = forced(offers,post)
    predicted = forced(offers,prediction)
    return dict(learned=voluntary(normal),direct=voluntary(offers),stop=first,
                rotate=voluntary(control),no_fee=voluntary(normal,0),
                equal=forced(normal,prediction),list=plan,periods=periods,
                simple=periods if window.since else plan,predict=predicted,
                gated=predicted if window.since else plan,total=forced(offers,window.monitor.estimate(count=True)),
                latest=forced(offers,window.latest),shuffled=forced(control,prediction))


def episode(models,heads,predictor,seed,g,p,parent,state,blocks,arrival,*,trace=None,selector=choices):
    """The immediate order is fixed before the first block. The later order
    shares its first purchases and sees only closed traffic at replenishment.
    """
    if type(arrival) is not int or not 1<=arrival<20:
        raise ValueError('invalid replenishment date')
    offers,topics,window,first,left,plan,n = setup(models,seed,p,parent,state)
    pool = tuple(o.case for o in offers)
    budget = sum(map(PRICE.get,plan))
    expected_first = fy.prices(pool,first)
    seen = {}
    def start():
        calls = {}
        def contact(c,a):
            if c.key in calls:
                raise ArithmeticError('repeated payment')
            calls[c.key] = a
            r = fr.fa.request(seed,g,p,parent,c,a)
            if seen.setdefault((c.key,a),r)!=r:
                raise ArithmeticError('unequal teacher')
            return r
        b = fr.Branch(parent,pool,budget,contact)
        b.buy(first)
        if calls!=expected_first:
            raise ArithmeticError('different first purchase')
        return b,calls
    current,calls = start()
    def commit(at):
        decisions = selector(heads,predictor,offers,topics,window,first,left,plan,n)
        if (set(decisions)!=set(ARMS) or decisions['list']!=plan or decisions['stop']!=first
                or window.monitor.clock!=at):
            raise ValueError('altered reference or date')
        for label,actions in decisions.items():
            validate(offers,first,actions,left,exact=label in EXACT)
        if trace is not None:
            trace.append((at,first,dict(decisions)))
        # Identical orders on the same initial state have identical transitions.
        # Execute each distinct order once, attribute its full cost to each arm.
        result = {first:current}
        for actions in decisions.values():
            if actions not in result:
                branch,ledger = start()
                if branch.model.pack()!=current.model.pack() or branch.replies!=current.replies:
                    raise ArithmeticError('different first response')
                branch.buy(actions)
                if ledger!=fy.prices(pool,actions):
                    raise ArithmeticError('wrong order')
                result[actions] = branch
        return {name:result[decisions[name]] for name in ARMS}
    immediate = commit(0)
    stream = iter(blocks)
    prefix = []
    for _ in range(arrival):
        block = read(stream)
        demand(window,block)
        prefix.append(block)
    later = commit(arrival)
    if immediate['list'].model.pack()!=later['list'].model.pack():
        raise ArithmeticError('different final list')
    history = prefix + [read(stream) for _ in range(arrival,20)]
    end = object()
    if next(stream,end) is not end:
        raise ValueError('extra traffic')
    # The evaluator runs after both immutable decisions. Lazy evaluation of
    # earlier answers always uses the model in force at that time.
    counts = [Counter(block) for block in history]
    total = sum(counts,Counter())
    original = {k:fr.answer(parent,k) for k in total}
    truth = {k:fr.fa.current(seed,p,fr.fa.turn_of(k[1]),k) for k in total}
    cache = {}
    def output(b,k):
        store = cache.setdefault(id(b),{})
        if k not in store:
            store[k] = fr.answer(b.model,k)
        return store[k]
    def account(branches,at):
        results = {}
        for b in branches.values():
            if id(b) in results:
                continue
            b.verify()
            stats = Counter()
            for t,block in enumerate(counts):
                before = t<at
                selected = current if before else b
                reference = current if before else branches['list']
                for k,uses in block.items():
                    y = output(selected,k)
                    ref = output(reference,k)
                    slot = 2 if y is None else int(y!=truth[k])
                    stats[FIELDS[slot]] += uses
                    if total[k]<=2:
                        stats[FIELDS[4+slot]] += uses
                    if original[k]==truth[k]:
                        stats['before_right'] += uses
                        stats['lost'] += uses*int(slot!=0)
                    elif original[k] is not None:
                        stats['before_wrong'] += uses
                    if y!=ref:
                        if not stats['effect']:
                            stats['effect'] = t+1
                        stats['different'] += uses
                        stats['gained'] += uses*int(slot==0)
                        stats['displaced'] += uses*int(ref==truth[k])
            stats['paid'] = sum(map(PRICE.get,b.actions))
            stats['missing'] = sum(v is None for v in b.replies.values())
            stats['own'] = b.actions[n:].count('check')
            stats['teach'] = b.actions.count('teach')
            stats['delayed'] = stats['paid']-(budget-left) if at else 0
            stats['changed'] = int(b.actions!=plan)
            results[id(b)] = [stats[k] for k in FIELDS]
        return {a:results[id(b)] for a,b in branches.items()}
    return [budget,left,account(immediate,0),account(later,arrival)]


def net(row,*,cost=True,price=4):
    return row[0]-price*row[1]-int(cost)*row[7]


def compare(records,primary,controls):
    def combined(record):
        return {name:sum(net(r[name]) for r in record) for name in controls}
    series = [combined(record) for record in records]
    results = {}
    for a in controls:
        if a!=primary:
            diffs = [s[primary]-s[a] for s in series]
            results[a] = [sum(diffs),sum(sorted(diffs)[:-2]),sum(d>0 for d in diffs),sum(d<0 for d in diffs)]
    return dict(results=results,passed=all(d>0 and trim>0 and wins>losses
                                           for d,trim,wins,losses in results.values()))


def run(seeds=TEST):
    seeds = starts(seeds,TEST)
    models,heads,predictor = fr.fit.load(),load(),fy.load()[0]
    paired = {seed:[] for seed in seeds}
    for seed,j,g,p,parent,state,kind,arrival in cases(seeds):
        paired[seed].append([kind,arrival,*episode(models,heads,predictor,seed,g,p,parent,state,
                                                  traffic(seed,j,kind),arrival)])
    scores = {}
    for i,view in enumerate(('now','later'),4):
        rows = [[entry[i] for entry in series] for series in paired.values()]
        scores[view] = dict(cap=compare(rows,'learned',ARMS),matched=compare(rows,'equal',EXACT))
    # Compact identical measurements without collapsing distinct case histories.
    packed = []
    for seed,series in paired.items():
        events = []
        for kind,arrival,budget,left,now,later in series:
            keys = {}
            views = []
            for view in (now,later):
                views.append([keys.setdefault(tuple(view[a]),len(keys)) for a in ARMS])
            events.append([kind,arrival,budget,left,*views,list(keys)])
        packed.append([seed,events])
    return dict(schema='vw-gc-1',published=0,source=fr.fit.DIGEST,forecast=fy.DIGEST,
                model=DIGEST,fields=FIELDS,arms=ARMS,starts=packed,scores=scores)


if __name__=='__main__':
    args = sys.argv[1:]
    if args==['fit']:
        result = train()
    elif not args:
        result = run()
    else:
        raise SystemExit('expected fit or no arguments')
    print(encode(result).decode())
