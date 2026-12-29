"""Measure answers reopened by fresh observations after an FA withdrawal."""
from dataclasses import astuple
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights.assess11fa import Case, encode, pin
from vibeweights.experts11el import Council
from vibeweights.reopen11fg import Event, Reliability, Timeline, Vault

if __package__:
    from . import assess11fa as fa
else:
    import assess11fa as fa


ep = fa.ep
SEEDS = range(304,320)
PROFILES = ('routine','fault','shift')
PHASES = ('closed','first','together','second','released')
SOURCES = {'complaint':('upstream',), 'echo':('upstream',), 'upstream':(),
           'first':(), 'second':(), 'copy':('first',)}
ARMS = ('continue','simple','learned')


def notices(seed,profile,parent,state):
    # A meaning change here comes *after* closure. Originals in shift and
    # routine were therefore taught and withdrawn under identical conditions.
    p = 'routine' if profile=='shift' else profile
    return tuple(c for c in fa.notices(seed,p,parent,state) if c.status=='withdrawn')


def draw(seed,p,parent,c):
    w,q = c.key
    t = fa.turn_of(q)
    index = 2*ep.WORLDS.index(w)+ep.cues(t).index(q)
    rng = ep.source(seed,t,77+index)
    old = parent.ask(ep.SCOPE,ep.ROOTS[w],q,*ep.TERMS).answer
    if old is None:
        raise ArithmeticError('unanswered role')
    correct = old==ep.labels(seed,t)[c.key]
    changed = rng.random()<.2 and p=='shift'
    correct = correct!=changed
    votes = tuple((name,correct!=(rng.random()<error))
                  for name,error in (('first',.07),('second',.31)))
    return correct,votes,changed


def fit():
    records = []
    for seed in fa.CALIBRATION:
        for i,g in enumerate(fa.TEACHING):
            p = PROFILES[(seed+i)%len(PROFILES)]
            parent,state,_ = fa.history(g,seed)
            for c in notices(seed,p,parent,state):
                correct,votes,_ = draw(seed,p,parent,c)
                records.append((correct,votes))
    return Reliability.fit(records)


def open_case(parent,c):
    return Timeline.open(parent,c,'original','complaint',10,SOURCES)


def events(votes):
    first,second = votes
    return (Event(first[0],'a',11,first[1]),Event(second[0],'b',12,second[1]),
            Event(first[0],'drop-a',13,None,'a'),Event(second[0],'drop-b',14,None,'b'))


def stages(parent,c,votes,policy):
    basis = open_case(parent,c)
    timeline = basis
    steps = []
    for i,phase in enumerate(PHASES):
        if i:
            timeline = timeline.advance(i-1,events(votes)[i-1])
        raw = timeline.pack()
        timeline = basis.restore(raw,pin(raw))
        simple = any(r.agrees is False for r in timeline.active())
        answer = timeline.ask(parent,policy,ep.SCOPE,ep.ROOTS[c.world],c.cue)
        held = answer.answer is None
        if held!=policy.hold(timeline) or (phase in ('closed','released') and (simple or held)):
            raise ArithmeticError('unauthorized suspension')
        steps.append((pin(raw),simple,held))
    return steps


def restart(folder):
    spec = json.loads((folder/'input').read_bytes())
    parent = Council.unpack((folder/'base').read_bytes(),spec['pin'])
    case = Case(*spec['case'])
    policy = Reliability(tuple(spec['prior']),tuple((s,tuple(count)) for s,count in spec['sources']))
    vault = Vault(folder/'host',folder/'work',open_case(parent,case),policy)
    current = vault.read()
    w,q = case.key
    answer = vault.ask(parent,ep.SCOPE,ep.ROOTS[w],q)
    return [current.revision,pin(current.pack()),answer.answer,answer.reason]


def sessions(parent,c,votes,policy):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        raw = parent.pack()
        (folder/'base').write_bytes(raw)
        (folder/'input').write_bytes(encode(dict(pin=pin(raw),case=astuple(c),
            prior=policy.prior,sources=policy.sources)))
        vault = Vault(folder/'host',folder/'work',open_case(parent,c),policy)
        current = vault.create()
        report = []
        for i in range(len(PHASES)):
            if i:
                current = vault.append(current,events(votes)[i-1])
            child = subprocess.run([sys.executable,'-B','-W','error',__file__,'--open',tmp],
                                   check=True,timeout=45,capture_output=True)
            result = json.loads(child.stdout)
            answer = current.ask(parent,policy,ep.SCOPE,ep.ROOTS[c.world],c.cue)
            if result!=[i,pin(current.pack()),answer.answer,answer.reason]:
                raise ArithmeticError('restart mismatch')
            report.append(result)
        return report


def run():
    policy = fit()
    rows = []
    reloaded = []
    for seed in SEEDS:
        for group in fa.TEACHING:
            parent,state,binding = fa.history(group,seed)
            original = parent.pack()
            for p in PROFILES:
                histories = []
                for c in notices(seed,p,parent,state):
                    correct,votes,changed = draw(seed,p,parent,c)
                    steps = stages(parent,c,votes,policy)
                    histories.append((c,correct,changed,steps))
                    if not reloaded and steps[1][2]:
                        reloaded = sessions(parent,c,votes,policy)
                # The policy never receives correctness, demand or the profile.
                uses = fa.exam(seed,p)
                scores = {phase:{k:[0,0,0] for k in ARMS} for phase in PHASES}
                for c,correct,_,decisions in histories:
                    n = uses[fa.turn_of(c.cue)][c.key]
                    for phase,(_,simple,held) in zip(PHASES,decisions,strict=True):
                        for arm,hold in zip(ARMS,(False,simple,held),strict=True):
                            scores[phase][arm][2 if hold else int(not correct)] += n
                rows.append(dict(seed=seed,group=group,profile=p,parent=binding,
                    cases=len(histories),changed=sum(h[2] for h in histories),
                    evidence=pin(encode([x[-1] for x in histories])),scores=scores))
            if parent.pack()!=original:
                raise ArithmeticError('changed original')
    if not reloaded:
        raise ArithmeticError('no live suspension to restart')
    totals = {k:[sum(r['scores'][phase][k][i] for r in rows for phase in PHASES[1:-1])
                 for i in range(3)] for k in ARMS}
    net = {k:r-4*w for k,(r,w,o) in totals.items()}
    return dict(schema='vw-fg-1',published=0,prior=policy.prior,sources=policy.sources,
                sessions=reloaded,rows=rows,totals=totals,net=net,
                passed=net['learned']>net['continue'] and totals['learned'][0]>totals['simple'][0])


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--open':
        print(encode(restart(Path(sys.argv[2]))).decode())
    else:
        print(encode(run()).decode())
