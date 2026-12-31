"""Cross participation, source quality and number on independent image panels."""
from dataclasses import dataclass
from random import Random
import json
import sys

from vibeweights import domain11ji as rules
from vibeweights.specialists11gh import pin,wire
if __package__:
    from . import panels11ji, share11jd as previous
else:
    import panels11ji, share11jd as previous

jd, lab, jc = previous.jd, previous.lab, previous.jc
ARMS = jd.ARMS+('size','quality','frozen','guard')
START = {'uci':27616,'fashion':27624,'kmnist':27632}


def model():
    data = (jc.HERE/'jd.json').read_bytes()
    if pin(data)!=previous.FROZEN:
        raise ValueError('changed JD')
    return jc.frozen(),tuple(json.loads(data)['model'])


def inputs(path, code):
    return ('uci', *jc.images(None,500,700)) if path is None else panels11ji.load(path,code)


@dataclass(frozen=True,slots=True)
class State:
    comparison: rules.Comparison
    votes: tuple
    features: tuple
    amounts: tuple
    mode: int
    received: int


def history(lesson,j,counts):
    slots, pixels, teachers = lesson
    origin = teachers[j][0]
    def side(k,count,sign,held):
        if type(count) is not int or not 5<=count<=len(slots[k])-64:
            raise ValueError('outside school allocation')
        ids = slots[k][62+count:64+count] if held else slots[k][64:62+count]
        return tuple((lab.center(pixels[i],origin),sign) for i in ids)
    def part(held):
        return tuple(item for k,count,sign in zip(lab.PAIRS[j],counts,(1,-1),strict=True)
                     for item in side(k,count,sign,held))
    return part(False),part(True)


def resolve(seed,lesson,j,counts,mode,parameters,initial=None,remove=0):
    beta, fit = parameters
    first,held = history(lesson,j,counts)
    donors = (previous.offers(seed,j,3,lesson[2])[:1] if mode==7
              else previous.offers(seed,j,mode,lesson[2]))
    view = jd.Snapshot(lab.ridge(first),donors,first)
    for name,_ in donors[:remove]:
        view = view.without(name)
    e,votes = previous.receive(view,held,beta)
    unique = len(set(dict(view.offers).values()))
    if len(view.offers)>1:
        alternate = jd.Snapshot(view.own,view.offers[::-1] if unique>1 else view.offers[:1],first)
        if jd.assemble(alternate,held,beta)!=e:
            raise ArithmeticError('order or copy dependence')
    result = rules.compare(e,fit,len(first)+len(held),unique,initial=initial)
    if not view.offers and len(set(result.rows))!=1:
        raise ArithmeticError('stale contribution')
    return State(result,tuple(votes),e.features,counts,mode,len(view.offers))


def measure(states,exam,truth,origins,rare,*,use_frozen):
    def group(state):
        rows = state.comparison.rows
        return rows if use_frozen else rows[:-2]+rows[-1:]
    weights = tuple(zip(*(group(t) for t in states),strict=True))
    changed = [j for j,t in enumerate(states) if t.mode!=0]
    results = previous.ink.deploy(weights,origins,exam)
    details = [(t.votes,t.features,t.amounts,t.mode,t.received) for t in states]
    return dict(bound=pin(wire((weights,details))), marks=jc.score(truth,results,changed,weights,rare),
                shares=[t.comparison.share for t in states],veto=sum(t.comparison.veto for t in states),
                available=sum(t.received for t in states))


def school(seed,data,parameters):
    x,y,exam,truth = data
    lesson = previous.select(seed,x,y)
    rare,mixed = previous.mixed(seed)
    ranks = Random(f'jd-mix-{seed}').sample(range(45),45)
    origins = [t[0] for t in lesson[2]]
    bank = {}
    def get(j,count,mode,*,initial=None,remove=0):
        key = (j,count,mode,initial,remove)
        if key not in bank:
            bank[key] = resolve(seed,lesson,j,(count,count),mode,parameters,initial,remove)
        return bank[key]
    panels = {}
    def record(name,states):
        panels[name] = measure(states,exam,truth,origins,rare,use_frozen=True)
    for count in (5,21):
        for name,mode in [('one',5),('two',0),('alien',7),('both',3)]:
            record(f'{count}-{name}',[get(j,count,mode) for j in range(45)])
    record('mixed',[get(j,n,k) for j,(n,k) in enumerate(mixed)])
    initial = [None]*45
    for level in (5,13,21):
        active = [get(j,level,3*((ranks.index(j)+int(level==13))%2),initial=initial[j])
                  for j in range(45)]
        record('t'+str(level),active)
        if level==5:
            initial = [t.comparison.share for t in active]
    empty = [get(j,21,t.mode,remove=2) for j,t in enumerate(active)]
    for j,t in enumerate(empty):
        if t.comparison != get(j,21,6).comparison:
            raise ArithmeticError('stale donor after rebuild')
    # No changed pair is scored as still retaining its original sources.
    record('removed',[get(j,21,6) for j in range(45)])
    return dict(seed=seed,slots=pin(wire(lesson[0])),rare=rare,panels=panels)


def run(path=None):
    name,*data = inputs(path,'ji')
    parameters = model()
    start = START[name]
    return dict(schema='vw-domain-1',published=0,fit=jc.FIT,prior=previous.FROZEN,
                dataset=name,size=len(data[-1]),arms=ARMS,
                schools=[school(seed,data,parameters) for seed in range(start,start+8)])


if __name__=='__main__':
    print(wire(run(*sys.argv[1:])).decode())
