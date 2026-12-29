"""Pay the GP uniform route, learn a transferable fusion rule on prior uses."""
from dataclasses import replace
import sys
from secrets import token_urlsafe

from vibeweights.fusion11gp2 import fit, combine, predict
from vibeweights.specialists11gh import dot, pin, wire

if __package__:
    from . import probe11gp as gp
else:
    import probe11gp as gp

TRAIN = range(24000,24128)
EXAM = range(24128,24384)
ARMS = ('target','selected','gh','uniform','same_gh','rotated','learned')


def paid(data,packets):
    slots,truth,counts,demand,local,later,_ = data
    base = gp.Workshop.start(token_urlsafe(24),local,counts,tuple(packets),'uniform')
    now = base
    own = []
    for t in range(gp.BUDGET):
        move = now.choose(demand,gp.BUDGET-t)
        if move.kind not in ('import','teach'):
            raise ArithmeticError('unexpected action')
        pool = tuple(gp.gh.pattern(i) for i in slots[move.word][404+3*t:407+3*t])
        now,_,lesson,_ = gp.opportunity(now,move,pool,truth,packets)
        if lesson:
            own.append(lesson)
    if now.costs!=(0,len(own),len(packets),0) or sum(now.costs)!=gp.BUDGET:
        raise ArithmeticError('incorrect lesson count')
    return (now,gp.teach(now,later)),base,tuple(own)+later


def instruction(seeds):
    for seed in seeds:
        data = gp.materials(seed)
        tasks = data[-1][:24]
        for world in gp.WORLDS:
            states,_,_ = paid(data,gp.market(seed,world,data)[0])
            for i,state in enumerate(states):
                subset = tasks[i::2]
                uses = predict(state,subset)
                for use,(w,x) in zip(uses,subset,strict=True):
                    yield use.observe(use.answer==int(dot(data[1][w],x)<0))


def removed(state,base,own,weights):
    # Independent lesson replay. The omitted packet is never installed.
    raw = state.pack()
    saved = gp.Workshop.restore(raw,pin(raw))
    taught = gp.teach(base,own)
    if saved.local!=taught.local or saved.counts!=taught.counts:
        raise ArithmeticError('changed local lessons')
    heads = []
    for row in saved.deliveries:
        cut = saved.withdraw(*row[:2])
        remaining = tuple(r for r in state.deliveries if r[:2]!=row[:2])
        reference = replace(taught,deliveries=remaining,
                            costs=(0,len(own),len(remaining),0))
        result = combine(cut,weights)
        if result!=combine(reference,weights):
            raise ArithmeticError('residual donor')
        heads.append(result)
    return heads


def summary(rows):
    results = {}
    for w in gp.WORLDS:
        group = [r for r in rows if r[1]==w]
        panels = []
        for j in (0,1):
            matrix = list(zip(*(r[-1][j::2] for r in group),strict=True))
            single = [sum(int(v[:6],16).bit_count() for v in m) for m in matrix]
            counts = [[int(v[6:],16).bit_count() for v in m] for m in matrix]
            deltas = {a:gp.gh.diff([x-y for x,y in zip(counts[-1],control,strict=True)])
                      for a,control in zip(ARMS[:-1],counts[:-1],strict=True)}
            panels.append(dict(single=single,triple=list(map(sum,counts)),diffs=deltas,
                               passed=all(d>0 and wins>losses for d,wins,losses,*_ in deltas.values())))
        results[w] = panels
    return results


def run(train=TRAIN,test=EXAM):
    gp.gh.validate(train,TRAIN)
    gp.gh.validate(test,EXAM)
    records = list(instruction(train))
    weights,rotated = fit(records)
    rows,jobs,expected,checks,after = [],[],[],[],[]
    for seed in test:
        data = gp.materials(seed)
        tasks = data[-1]
        for world in gp.WORLDS:
            packets,_ = gp.market(seed,world,data)
            stages,base,own = paid(data,packets)
            branches = [gp.branch(data,packets,arm) for arm in ARMS[:3]]
            heads = [head for br in branches for head in br[0]]
            heads.extend(s.head() for s in stages)
            heads.extend(replace(s,mode='gh').head() for s in stages)
            heads.extend(combine(s,coef) for coef in (rotated,weights) for s in stages)
            cuts = removed(stages[1],base,own,weights)
            jobs.append(gp.lab.job(heads,tasks))
            expected.append([h.solve(tasks) for h in heads])
            checks.append(gp.lab.job(cuts,tasks))
            after.append([h.solve(tasks) for h in cuts])
            rows.append([seed,world,list(stages[0].costs),
                         sum(i!=20 for i in bytes.fromhex(branches[1][1]))])
    outputs,replay = gp.lab.restart(jobs)
    alone,isolated = gp.lab.restart([(heads[-2:],tasks) for heads,tasks in jobs])
    undo,withdrawn = gp.lab.restart(checks)
    if (wire(outputs)!=wire(expected) or wire(undo)!=wire(after)
            or wire(alone)!=wire([v[-2:] for v in expected])):
        raise ArithmeticError('isolated reply mismatch')
    for row,(_,tasks),answers in zip(rows,jobs,outputs,strict=True):
        truth = {w:gp.gh.target(row[0],w) for w in gp.WORDS}
        goals = [int(dot(truth[w],x)<0) for w,x in tasks]
        row.append(gp.scores(goals,answers))
    stats = summary(rows)
    return dict(schema='vw-fusion-1',published=0,arms=ARMS,training=pin(wire(records)),
                uses=len(records),weights=weights,rotated=rotated,rows=rows,summary=stats,
                replay=replay,isolated=isolated,removed=withdrawn,
                passed=all(stats[w][1]['passed'] for w in ('independent','shared')))


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
