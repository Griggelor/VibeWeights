"""Independent replenishment, common first bill, no option to take back a payment."""
import json
from random import Random
import sys

from vibeweights.assess11fa import PRICE, encode, pin
from vibeweights.demand11fr import direct, finish
from vibeweights.reallocate11fy import Predictor, Window, tranche
if __package__:
    from . import reserve11fx as fx
else:
    import reserve11fx as fx

fr = fx.fr
STARTS = range(560,592)
ARMS = ('predict','rotate','periods','latest','total','prior','list','advance')
FILE = fx.FILE.with_name('weights.json')
DIGEST = '0a286e55434969f32c3b8efcfa58db32509d966921ddcb24f147f3ce2e95f1bd'


def fit():
    return dict(schema='vw-fy-pair',heads=[h.pack().decode() for h in Predictor.learn(fx.closed())])


def load():
    raw = FILE.read_bytes()
    if pin(raw)!=DIGEST:
        raise ValueError('wrong learning history')
    return tuple(Predictor.unpack(s.encode(),pin(s.encode())) for s in json.loads(raw)['heads'])


def prices(pool, plan):
    return {c.key:a for c,a in zip(pool,plan,strict=True) if PRICE[a]}


def allocate(predictors,window,offers,topics,first,left,plan):
    p,q = predictors
    estimates = dict(predict=p.estimate(window),rotate=q.estimate(window),
                     periods=window.monitor.estimate(),latest=window.latest,
                     total=window.monitor.estimate(count=True),prior=window.before)
    decisions = {a:finish(offers,topics,shares,first,left) for a,shares in estimates.items()}
    decisions['list'] = plan
    return decisions


def episode(models, predictors, seed, group, profile, parent, state, blocks, arrival, *, trace=None,
            selector=None, names=ARMS):
    if type(arrival) is not int or not 1<=arrival<20:
        raise ValueError('invalid replenishment')
    old,extra,head,_ = models
    cases,options = fr.fk.inputs(seed,profile,parent,state)
    split,capped = fr.fk.offers(old,extra,cases,options)
    joint = fr.fk.equal_spend(split,capped)
    plan = split if head.choose(cases,options,split,joint)=='split' else joint
    offers = direct(old,extra,cases,options)
    pool = tuple(o.case for o in offers)
    topics = tuple(fr.topic(c.key) for c in pool)
    window = Window(fr.prior(state))
    first,left = tranche(offers,topics,window.before,plan)
    budget = sum(map(PRICE.get,plan))
    seen = {}
    def contact(c,a):
        r = fr.fa.request(seed,group,profile,parent,c,a)
        if seen.setdefault((c.key,a),r)!=r:
            raise ArithmeticError('unequal teacher')
        return r
    branches = {a:fr.Branch(parent,pool,budget,contact) for a in names}
    for a,b in branches.items():
        b.buy(plan if a=='advance' else first)
        if a!='advance' and prices(pool,b.actions)!=prices(pool,first):
            raise ArithmeticError('unequal initial purchase')
    if trace is not None:
        trace.append((0,first))
    totals,original,truth,outputs = fr.Counter(),{},{},{a:fr.Counter() for a in names}
    stream, end = iter(blocks),object()
    for t in range(20):
        if t==arrival:
            choices = allocate if selector is None else selector
            decisions = choices(predictors,window,offers,topics,first,left,plan)
            if set(decisions)!=set(names)-{'advance'} or decisions.get('list')!=plan:
                raise ValueError('incomplete or altered reference')
            if trace is not None:
                trace.append((t,dict(decisions)))
            for a,actions in decisions.items():
                branches[a].buy(actions)
            if 'advance' in branches and branches['list'].model.pack()!=branches['advance'].model.pack():
                raise ArithmeticError('different final FK')
        block = fr.read_block(stream,end)
        counts = fr.Counter(block)
        totals.update(counts)
        traffic = [0]*len(fr.TOPICS)
        for k,n in counts.items():
            traffic[fr.topic(k)] += n
            if k not in original:
                original[k] = fr.answer(parent,k)
                truth[k] = fr.fa.current(seed,profile,fr.fa.turn_of(k[1]),k)
            for a,b in branches.items():
                out = fr.answer(b.model,k)
                outputs[a][k,2 if out is None else int(out!=truth[k])] += n
        window.observe(t,tuple(traffic))
    if next(stream,end) is not end:
        raise ValueError('unexpected extra traffic')
    changes = {a:(left,int(b.actions!=plan)) for a,b in branches.items() if a!='advance'}
    return fr.summarize(branches,outputs,totals,truth,original,cases,budget,changes),left


def run(seeds=STARTS):
    models,predictors = fr.fit.load(),load()
    starts = []
    profiles = {k:{a:[0]*len(fr.FIELDS) for a in ARMS} for k in fr.KINDS}
    for seed in seeds:
        order = list(fr.KINDS)*4
        Random('FR-order-'+str(seed)).shuffle(order)
        arms = {a:[0]*len(fr.FIELDS) for a in ARMS}
        events = []
        for g in fr.fa.TEACHING:
            parent,state,_ = fr.fa.history(g,seed)
            for p in fr.fa.PROFILES:
                j = len(events)
                kind = order[j]
                onset,blocks = fr.stream(seed,j,kind)
                arrival = Random(f'FY-new-{seed}-{j}').randint(6,14)
                rows,left = episode(models,predictors,seed,g,p,parent,state,blocks,arrival)
                events.append([kind,onset,arrival,left,rows['predict'][7]])
                for a,row in rows.items():
                    for target in (profiles[kind][a],arms[a]):
                        for i,n in enumerate(row):
                            target[i] += n
        starts.append(dict(seed=seed,arms=arms,events=events))
    differences = fr.comparisons(starts,ARMS)
    return dict(schema='vw-fy-1',published=0,model=fr.fit.DIGEST,forecast=DIGEST,
                fields=fr.FIELDS,starts=starts,profiles=profiles,comparisons=differences,
                passed=all(d>0 and trim>0 and wins>losses for name,(d,trim,wins,losses)
                           in differences.items() if name!='advance'))


if __name__=='__main__':
    if sys.argv[1:]==['fit']:
        print(encode(fit()).decode())
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('use fit or no arguments')
