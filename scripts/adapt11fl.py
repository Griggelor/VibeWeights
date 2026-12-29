"""Chronological replay on FG councils with switched source error rates."""
from dataclasses import astuple
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights.adapt11fl import Panel, RecoverableVault
from vibeweights.assess11fa import encode, pin
from vibeweights.reopen11fg import Event, Timeline

if __package__:
    from . import reopen11fg as fg
else:
    import reopen11fg as fg

SEEDS = range(448,464)
CONDITIONS = ('switch','new','kin')
ARMS = ('first','overall','recent','paid','adapt')
ep = fg.ep


def sample(seed, profile, parent, case):
    # Reuse FG's observation stream, profile shift and withdrawn-answer filter.
    correct, _, changed = fg.draw(seed,profile,parent,case)
    w,q = case.key
    turn = fg.fa.turn_of(q)
    rng = ep.source(seed,turn,77+2*ep.WORLDS.index(w)+ep.cues(turn).index(q))
    rng.random()  # meaning change in draw
    rates = (.07,.31) if (seed-448)//4 % 2 == 0 else (.31,.07)
    return correct, changed, tuple(correct != (rng.random()<p) for p in rates)


def observe(parent, case, names, votes, kin):
    graph = dict(fg.SOURCES, newcomer=(), family=(), first=('family',), sibling=('family',))
    basis = Timeline.open(parent,case,'original','complaint',10,graph)
    timeline = basis
    for i,(name,agrees) in enumerate(zip(names,votes,strict=True)):
        timeline = timeline.advance(i,Event(name,f'v{i}',11+i,agrees))
    if kin:
        try:
            timeline.advance(2,Event('sibling','copy',13,votes[0]))
        except ValueError as exc:
            if str(exc) != 'overlapping witnesses':
                raise
        else:
            raise ArithmeticError('dependent voice admitted')
    raw = timeline.pack()
    return basis.restore(raw,pin(raw))


def _reject(operation, message):
    try:
        operation()
    except ValueError as exc:
        if str(exc) != message:
            raise
        return str(exc)
    raise ArithmeticError('expected rejection: '+message)


def storage(parent, case, policy):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        raw = parent.pack()
        (folder/'base').write_bytes(raw)
        (folder/'input').write_bytes(encode(dict(pin=pin(raw),case=astuple(case),
            prior=policy.prior,sources=policy.sources)))
        vault = RecoverableVault(folder/'host',folder/'work',fg.open_case(parent,case),policy)
        current = vault.create()
        sessions, sizes, blocked = [], [], {}

        def child():
            result = subprocess.run([sys.executable,'-B','-W','error',fg.__file__,'--open',tmp],
                                    capture_output=True,check=True,timeout=45)
            data = json.loads(result.stdout)
            answer = vault.ask(parent,ep.SCOPE,ep.ROOTS[case.world],case.cue)
            if data != [current.revision,pin(current.pack()),answer.answer,answer.reason]:
                raise ArithmeticError('restart mismatch')
            sessions.append(data)

        def measure():
            sizes.append([current.revision,(vault.work/pin(current.pack())).stat().st_size,
                          sum(path.stat().st_size for path in vault.work.iterdir())])

        child()
        measure()
        for i in range(1,128):
            current = vault.append(current,Event('first',f'v{i}',10+i,False))
            if i in (1,8,32,64,127):
                measure()
        child()
        stale = current.pack()
        current = vault.append(current,Event('first','release',138,None,'v127'))
        measure()
        child()
        if not sessions[0][2] or sessions[1][2] is not None or sessions[2][2:]!=sessions[0][2:]:
            raise ArithmeticError('expected suspension then release')

        # Orphan after a real failed host update: write succeeded, DB rolled back.
        from contextlib import closing
        with closing(vault._connect()) as db, db:
            db.execute("CREATE TRIGGER skip BEFORE UPDATE ON heads BEGIN SELECT RAISE(IGNORE); END")
        future = Event('first','future',139,False)
        blocked['update'] = _reject(lambda:vault.append(current,future),'observation not recorded')
        with closing(vault._connect()) as db, db:
            db.execute('DROP TRIGGER skip')
        orphan = (vault.work/pin(current.advance(128,future).pack())).read_bytes()
        displaced = folder/'loose'
        (vault.work/pin(current.pack())).rename(displaced)
        blocked['missing'] = _reject(vault.read,'missing object')
        for label,bad in [('stale',stale),('damaged',displaced.read_bytes()+b' '),('future',orphan)]:
            blocked[label] = _reject(lambda:vault.recover(bad),'wrong timeline anchor')
        if vault.recover(displaced.read_bytes()) != current:
            raise ArithmeticError('invalid recovery')
        blocked['late'] = _reject(lambda:vault.append(current,Event('second','late',137,False)),
                                  'old, repeated or dependent observation')
        child()
        measure()
        return dict(basis=json.loads(vault.basis.pack()),policy=astuple(policy),
                    sizes=sizes,orphan=len(orphan),loose=displaced.stat().st_size,
                    blocked=blocked,sessions=sessions)


def batch(seed, condition, inputs, completed):
    second = 'newcomer' if condition=='new' and seed>=456 else 'second'
    panel = Panel.before(completed,('first',second))
    scores = {arm:[0,0,0,0] for arm in ARMS}
    cases, resolved = [], []
    for group,profile,parent,c,correct,changed,votes,n in inputs:
        timeline = observe(parent,c,panel.names,votes,condition=='kin')
        answer = timeline.ask(parent,panel,ep.SCOPE,ep.ROOTS[c.world],c.cue)
        keep, cost = panel.controls(timeline,lambda:correct)
        keep['adapt'] = answer.answer is not None
        if not keep['adapt'] and answer.reason!='new-evidence':
            raise ArithmeticError('unexpected abstention')
        for arm,active in keep.items():
            scores[arm][int(not correct) if active else 2] += n
        scores['paid'][3] += cost
        cases.append([group,profile,c.world,c.cue,correct,changed,*votes,n,keep['adapt']])
        resolved.append((correct,panel.votes(timeline)))
    completed.append(resolved)
    return dict(seed=seed,second=second,overall=panel.overall,recent=panel.recent,
                policy=astuple(panel.policy) if panel.policy else None,cases=cases,
                rejected=len(cases) if condition=='kin' else 0,scores=scores)


def net(rows):
    return {arm:sum(r-4*w-cost for row in rows for r,w,_,cost in [row['scores'][arm]])
            for arm in ARMS}


def run(seeds=SEEDS):
    history = {c:[] for c in CONDITIONS}
    series = {c:[] for c in CONDITIONS}
    memory = None
    parents = []
    for seed in seeds:
        inputs, frozen = [], []
        for group in fg.fa.TEACHING:
            parent,state,_ = fg.fa.history(group,seed)
            frozen.append((parent,parent.pack()))
            for profile in fg.PROFILES:
                demand = fg.fa.exam(seed,profile)
                for c in fg.notices(seed,profile,parent,state):
                    n = demand[fg.fa.turn_of(c.cue)][c.key]
                    inputs.append((group,profile,parent,c,*sample(seed,profile,parent,c),n))
        if memory is None and history['switch'] and inputs:
            policy = Panel.before(history['switch'],('first','second')).policy
            parent,c = inputs[0][2:4]
            if policy and policy.hold(fg.open_case(parent,c).advance(0,Event('first','v1',11,False))):
                memory = storage(parent,c,policy)
                memory['seed'] = seed
        for condition in CONDITIONS:
            series[condition].append(batch(seed,condition,inputs,history[condition]))
        if any(parent.pack()!=raw for parent,raw in frozen):
            raise ArithmeticError('council changed')
        parents.append([pin(raw) for _,raw in frozen])
    if not memory:
        raise ArithmeticError('missing live recovery')
    totals = {k:[net(rows),net(rows[4:])] for k,rows in series.items()}
    return dict(schema='vw-fl-1',published=0,parents=parents,series=series,storage=memory,
                net=totals,passed=all(t['adapt']>max(t['overall'],t['recent']) for t in totals['switch']))


if __name__=='__main__':
    print(encode(run()).decode())
