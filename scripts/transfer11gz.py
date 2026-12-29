"""Measure post-purchase suitability separately from time lost to imports."""
from dataclasses import replace
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import sys
from secrets import token_urlsafe

from vibeweights import transfer11gz as t
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import fusion11gp2 as f
else:
    import fusion11gp2 as f

gp = f.gp
WORDS = gp.WORDS
SPACE = t.Space(tuple(gp.gh.pattern(i) for i in range(512)))
TRAIN = range(24512,24640)
EXAM = range(24640,24736)
CHANGE = range(24736,24832)
LINEAGE = range(24832,24928)
WORLDS = ('aligned','shared','partial','unrelated','mixed')
ARMS = ('start','target','gp2','mean','gh','no_source','belief','first','margin','active',
        'complete','stop','rule','chosen')
DRIFT = ('retain','sum','private','recent','adaptive')
RELAY = ('private','direct','echo','relay','without_a','without_b','remove_relay')
BASE = 'cc4ef8ed39f85f700d0e4477b5f1f17333c94a786b885b506392b38357e56b22'


def coefficients():
    raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/selection11gp/fusion11gp2.json').read_bytes()
    if pin(raw)!=BASE:
        raise ValueError('GP2 reference changed')
    return tuple(json.loads(raw)['weights'])


def packets(seed,world,data):
    if world in ('aligned','shared'):
        return gp.market(seed,world,data)[0]
    if world not in ('partial','unrelated','mixed','uneven'):
        raise ValueError('unknown source population')
    result = {}
    for i,source in enumerate(gp.SOURCES):
        focus = Random(f'gz-skills-{seed}-{i}').sample(WORDS,2)
        rules = {}
        for w,v in data[1].items():
            rng = Random(f'gz-{seed}-{world}-{i}-{w}')
            if world=='partial':
                rules[w] = tuple(-z if rng.randrange(5)==0 else z for z in v)
            elif world=='unrelated' or world=='mixed' and w not in focus:
                rules[w] = gp.gh.pattern(rng.randrange(512))
            else:
                rules[w] = v
        raw = gp.lab.train_export(seed,'aligned',data[0],rules,i,WORDS)
        for word,values in t.Head.restore(raw,pin(raw)).weights:
            result[source,word] = t.Head.build({word:values}).pack()
    return result


def observe(truth,x,direction):
    choice = t.Decision(x,int(dot(direction,x)<0))
    return choice.observe(choice.answer==int(dot(truth,x)<0))


def history(data):
    slots,truth,counts,_,local = data[:5]
    history = {}
    for word,v in local.weights:
        zero = (0,)*len(v)
        history[word] = tuple(observe(truth[word],gp.gh.pattern(i),zero)
                              for i in slots[word][396:396+counts[word]])
        if tuple(sum(x[k]*y for x,y in history[word]) for k in range(len(v)))!=v:
            raise ArithmeticError('mismatched initial teaching')
    return history


def sources(state):
    return {w:tuple(v for _,k,_,_,v in state.deliveries if k==w) for w in WORDS}


def belief(own,received=None):
    return t.Head.build({w:SPACE.estimate(own[w],received[w] if received else ()).row for w in WORDS})


def extend(own,later):
    return {w:rows+tuple((x,y) for k,x,y in later if k==w) for w,rows in own.items()}


def begin(data,market):
    return gp.Workshop.start(token_urlsafe(24),data[4],data[2],tuple(market),'uniform')


def inspect(initial,own,market):
    w = max(own,key=lambda k:len(own[k]))
    state = initial
    for s in gp.SOURCES:
        move = gp.Move('import',w,s)
        state = gp.apply(state,move,market[s,w])
    return state,t.scout(own[w],sources(state)[w])


def course(data,state,own,market,buy,policy='active'):
    if type(buy) is not bool or policy not in ('active','margin','first'):
        raise ValueError('invalid route')
    slots,truth,_,demand = data[:4]
    paid = sum(state.costs)
    own = own.copy()
    trace = []
    for step in range(paid,10):
        move = replace(state,mode='uniform' if buy else 'target').choose(demand,10-step)
        if move.kind=='import':
            state = gp.apply(state,move,market[move.source,move.word])
            continue
        w = move.word
        pool = tuple(gp.gh.pattern(i) for i in slots[w][404+3*step:407+3*step])
        given = sources(state)[w]
        if policy=='margin':
            x = state.question(move,pool)
        elif policy=='first':
            x = pool[0]
        else:
            x = SPACE.ask(own[w],given,pool)
        observation = observe(truth[w],x,SPACE.estimate(own[w],given).row)
        state = gp.apply(state,move,observation)
        own[w] += (observation,)
        trace.append(3*WORDS.index(w)+pool.index(x))
    if (sum(state.costs)!=10 or state.costs[1]!=len(trace) or state.costs[2]!=(8 if buy else paid)
            or any(len(own[w])!=c for w,c in state.counts)):
        raise ArithmeticError('changed bill or local lesson')
    return state,own,bytes(trace).hex()


def train(seeds):
    samples = []
    for seed in seeds:
        data = gp.materials(seed)
        own = history(data)
        for world in WORLDS:
            market = packets(seed,world,data)
            start,features = inspect(begin(data,market),own,market)
            bought = bool(Random(f'gz-teach-{seed}-{world}').randrange(2))
            end,log,_ = course(data,start,own,market,bought)
            head = belief(log,sources(end))
            tasks = data[-1][:24]
            plan = head.solve(tasks)
            hits = sum(a==int(dot(data[1][w],x)<0) for a,(w,x) in zip(plan,tasks,strict=True))
            samples.append((features,bought,hits,len(tasks)))
    return t.fit(samples),samples


class Panel:
    def __init__(self):
        self.jobs,self.expected,self.rows = [],[],[]

    def add(self,header,models,data):
        tasks = data[-1]
        goals = [int(dot(data[1][w],x)<0) for w,x in tasks]
        plans = [h.solve(tasks) for h in models]
        self.jobs.append(gp.lab.job(models,tasks))
        self.expected.append(plans)
        self.rows.append([*header,gp.scores(goals,plans)])

    def publish(self):
        actual,mark = gp.lab.restart(self.jobs)
        if wire(actual)!=wire(self.expected) or pin(wire(actual))!=mark:
            raise ArithmeticError('standalone applications disagree')
        return dict(rows=self.rows,replay=mark)


def trial(seed,world,data,weights,beta,panel):
    own = history(data)
    market = packets(seed,world,data)
    start = begin(data,market)
    pilot,x = inspect(start,own,market)
    choose = t.purchase(x,weights)
    rule = x[1]+x[2]>=12
    baseline,log,path = course(data,start,own,market,True,'margin')
    later = gp.teach(baseline,data[5])
    logs = (log,extend(log,data[5]))
    own_pair = (own,extend(own,data[5]))
    models = [belief(h) for h in own_pair]
    models.extend(gp.branch(data,market,'target')[0])
    models.extend(f.combine(s,beta) for s in (baseline,later))
    models.extend(s.head() for s in (baseline,later))
    models.extend(replace(s,mode='gh').head() for s in (baseline,later))
    models.extend(belief(h) for h in logs)
    models.extend(belief(h,sources(baseline)) for h in logs)
    paths = [path]
    for init,buy,method in ((start,False,'first'),(start,False,'margin'),(start,False,'active'),
                            (pilot,True,'active'),(pilot,False,'active')):
        state,h,trace = course(data,init,own,market,buy,method)
        models.extend(belief(r,sources(state)) for r in (h,extend(h,data[5])))
        paths.append(trace)
    follow,stop = models[-4:-2],models[-2:]
    models.extend(follow if rule else stop)
    models.extend(follow if choose else stop)
    if len(models)!=2*len(ARMS):
        raise ArithmeticError('wrong comparison set')
    gap = next(i for i,w in enumerate(WORDS) if not data[2][w])
    panel.add([seed,world,gap,x,choose,rule,paths],models,data)


def fresh(slots):
    return {w:[gp.gh.pattern(i) for i in sorted(set(range(512))-set(slots[w]))] for w in WORDS}


def drift(seed,weights,panel):
    data = gp.materials(seed)
    own = history(data)
    market = packets(seed,'aligned',data)
    pilot,x = inspect(begin(data,market),own,market)
    choose = t.purchase(x,weights)
    end,log,path = course(data,pilot,own,market,choose)
    given = sources(end)
    retain = belief(log,given)
    pool = fresh(data[0])
    order = Random(f'hl-places-{seed}').sample(WORDS,2)
    turn = Random(f'hl-time-{seed}').choice((2,4,6))
    for world in ('stable','change'):
        truth = dict(data[1])
        changed = tuple(order) if world=='change' else ()
        for w in changed:
            truth[w] = tuple(-z for z in truth[w])
        extra = {}
        cuts = []
        adaptive = {}
        for w in WORDS:
            extra[w] = ()
            for j in range(8):
                # The teacher alone knows which rule currently holds.
                v = SPACE.update(log[w],extra[w],given[w])[0].row
                item = observe(truth[w] if j>=turn else data[1][w],pool[w][j],v)
                extra[w] += (item,)
            result,cut = SPACE.update(log[w],extra[w],given[w])
            adaptive[w] = result.row
            cuts.append(cut)
        all_own = {w:log[w]+extra[w] for w in WORDS}
        models = [retain,belief(all_own,given),belief(all_own),
                  belief({w:extra[w][-4:] for w in WORDS}),t.Head.build(adaptive)]
        panel.add([seed,world,choose,path,turn,changed,cuts],models,(None,truth,data[-1]))


def flatten(own):
    return tuple((w,x,y) for w in WORDS for x,y in own[w])


def chain(seed,world,panel):
    data = gp.materials(seed)
    if world=='uneven':
        truth = {}
        for w,v in data[1].items():
            factors = Random(f'hp-scale-{seed}-{w}').sample((3,3,3,3,1,1,1,1,1),len(v))
            truth[w] = tuple(a*b for a,b in zip(v,factors,strict=True))
        counts = data[2]
        private = tuple(r for w in WORDS for r in gp.gh.paid(
            f'hp-own-{seed}-{w}',(w,),truth,data[0],396,counts[w]))
        later = gp.gh.paid(f'hp-more-{seed}',WORDS,truth,data[0],434,4)
        own = gp.Team.build('pupil',(),gp.Expert.build('home','own',dict.fromkeys(WORDS,(0,)*9)))
        data = (data[0],truth,counts,data[3],own.learn(private).local,later,data[-1])
    market = packets(seed,world,data)
    paid,log,path = course(data,begin(data,market),history(data),market,True)
    owners = tuple((s,t.Head.build({w:r for a,w,_,_,r in paid.deliveries if a==s})) for s in gp.SOURCES)
    parent = t.Pupil('relay',flatten(extend(log,data[5])),gp.SOURCES)
    pool = fresh(data[0])
    personal = {w:() for w in WORDS}
    plans = []
    cuts = []
    for lo,hi in ((0,2),(2,6)):
        for w in WORDS:
            for x in pool[w][lo:hi]:
                personal[w] += (observe(data[1][w],x,SPACE.estimate(personal[w]).row),)
        child = t.Pupil('pupil',flatten(personal),('relay','A'))
        graph = t.Lineage(owners,(parent,child))
        full = graph.compile(SPACE,WORDS)
        direct = t.Lineage(owners,(replace(child,parents=gp.SOURCES),)).compile(SPACE,WORDS)
        echo = graph.compile(SPACE,WORDS,deduplicate=False)
        revised = []
        for source in (*gp.SOURCES,'relay'):
            reduced = graph.withdraw(source).compile(SPACE,WORDS)
            # Build anew, never receiving the removed root or relay.
            roots = tuple(pair for pair in owners if pair[0]!=source)
            upstream = tuple(replace(p,parents=tuple(k for k in p.parents if k!=source))
                             for p in (parent,child) if p.key!=source)
            if reduced!=t.Lineage(roots,upstream).compile(SPACE,WORDS):
                raise ArithmeticError('stale ancestral contribution')
            revised.append(reduced)
            cuts.append(pin(reduced.pack()))
        plans.append([belief(personal),direct,echo,full,*revised])
    panel.add([seed,world,path,pin(wire(cuts))],
              [h for pair in zip(*plans,strict=True) for h in pair],data)


def run(teach=TRAIN,test=EXAM,changes=CHANGE,relays=LINEAGE):
    for selected,allowed in zip((teach,test,changes,relays),(TRAIN,EXAM,CHANGE,LINEAGE),strict=True):
        gp.gh.validate(selected,allowed)
    beta = coefficients()
    weights,records = train(teach)
    primary,change,second = Panel(),Panel(),Panel()
    for seed in test:
        data = gp.materials(seed)
        for world in WORLDS:
            trial(seed,world,data,weights,beta,primary)
    for seed in changes:
        drift(seed,weights,change)
    for seed in relays:
        for world in ('aligned','uneven'):
            chain(seed,world,second)
    return dict(schema='vw-transfer-1',published=0,base=BASE,weights=weights,
                teaching=records,arms=ARMS,drift=DRIFT,relay=RELAY,
                primary=primary.publish(),change=change.publish(),second=second.publish())


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
