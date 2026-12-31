"""Pay for extra class lessons before withdrawal. Keep all own experience."""
from dataclasses import astuple
from random import Random
import sys

from vibeweights.specialists11gh import pin,wire
if __package__:
    from . import domain11ji as study
else:
    import domain11ji as study

rules = study.rules
START = {'uci':27640,'fashion':27648,'kmnist':27656}
ARMS = tuple(k for k in study.ARMS if k!='frozen')
WAYS = ('none','need','least','error','cycle')


def history(counts,states):
    stats = [[0]*4 for _ in counts]
    for pair,state in zip(study.lab.PAIRS,states,strict=True):
        for i,(own,external) in enumerate(state.votes):
            target = i//2
            group = stats[pair[target]]
            group[0] += 1
            group[1] += own!=target
            group[2] += external!=target
            group[3] += own!=external
    return tuple(rules.History(n,*row) for n,row in zip(counts,stats,strict=True))


def school(seed,data,parameters):
    x,y,exam,truth = data
    counts = Random(f'jj-size-{seed}').sample([5,9,9,13,13,13,17,17,21,21],10)
    rare = counts.index(5)
    _,layout = study.previous.mixed(seed)
    lesson = study.previous.select(seed,x,y)
    origins = [t[0] for t in lesson[2]]
    bank = {}
    def states(amounts,remove):
        result = []
        for j,(a,b) in enumerate(study.lab.PAIRS):
            pair = amounts[a],amounts[b]
            key = j,pair,remove
            if key not in bank:
                bank[key] = study.resolve(seed,lesson,j,pair,layout[j][1],parameters,remove=remove)
            result.append(bank[key])
        return result
    initial = states(counts,0)
    prior = history(counts,initial)
    start = Random(f'jj-cycle-{seed}').randrange(10)
    # Bind all orders before receiving or scoring any lesson.
    choices = {k:rules.order(prior,8,k,start) if k!='none' else () for k in WAYS}
    panels = {}
    for way,order in choices.items():
        revised = [n+order.count(i) for i,n in enumerate(counts)]
        if sum(revised)!=sum(counts)+len(order):
            raise ArithmeticError('lesson accounting')
        for remove in range(3):
            active = states(revised,remove)
            if remove:
                original = states(counts,remove)
            else:
                original = initial
            for j,(a,b) in enumerate(study.lab.PAIRS):
                if a not in order and b not in order and active[j]!=original[j]:
                    raise ArithmeticError('unaffected pair changed')
                if remove==2 and (active[j].received or len(set(active[j].comparison.rows))!=1):
                    raise ArithmeticError('stale contribution')
            panels[f'{way}-{remove}'] = study.measure(active,exam,truth,origins,rare,use_frozen=False)
    return dict(seed=seed,slots=pin(wire(lesson[0])),rare=rare,prior=list(map(astuple,prior)),
                orders=choices,own=sum(counts),teachers=640,panels=panels)


def run(path=None):
    name,*data = study.inputs(path,'jj')
    parameters = study.model()
    start = START[name]
    return dict(schema='vw-retain-1',published=0,fit=study.jc.FIT,prior=study.previous.FROZEN,
                dataset=name,size=len(data[-1]),arms=ARMS,
                schools=[school(seed,data,parameters) for seed in range(start,start+8)])


if __name__=='__main__':
    print(wire(run(*sys.argv[1:])).decode())
