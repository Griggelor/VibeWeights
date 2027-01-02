"""Rehearse new methods on a closed set of real lessons, without a teacher."""
from dataclasses import dataclass
from random import Random

from .dream_cycle import _local, _loss
from .dream_search import START, TRIALS, child, evidence, sleep
from . import growth12 as g


@dataclass(frozen=True)
class Experience:
    pool: tuple
    rows: tuple

    def __post_init__(self):
        if (type(self.pool) is not tuple or type(self.rows) is not tuple
                or len(self.pool)!=32 or len(self.rows)!=24
                or any(type(row) is not tuple for row in self.rows)):
            raise ValueError('incomplete experience')
        g._points(self.pool)
        evidence(self.rows)
        if set(dict(self.rows))-set(self.pool):
            raise ValueError('foreign observation')

    def imagine(self,pop,bank,seed):
        prefix = self.rows[:16]
        available = set(self.pool).difference(dict(prefix))
        return sleep(pop,bank,prefix,available,_local(self.pool,prefix),seed)


@dataclass(frozen=True)
class Learning:
    proposed: tuple
    released: tuple
    validation: tuple
    generations: tuple
    steps: int
    proposals: int


def rehearse(experiences,bank,seed,*,random_parents=False):
    """Select program sequences. One payoff per distinct program and episode.

    No examiner access. Eight archived lessons remain sealed until the last
    generation. Repeated proposals are recomputed for equal search budgets but
    never earn extra credit. No changes to the archive or incoming population.
    """
    memories = tuple(experiences)
    if len(memories)!=24 or len({tuple(sorted(x.rows)) for x in memories})!=24:
        raise ValueError('expected 24 distinct archived lessons')
    rng = Random(seed)
    pop = START
    rounds = []
    steps = proposals = 0
    known = {}
    def evaluate(group,start,stop):
        nonlocal steps,proposals
        totals = dict.fromkeys(group,0)
        chosen = 0
        for i in range(start,stop):
            history = memories[i]
            night = history.imagine(group,bank,seed+i)
            proposals += len(group)*TRIALS
            steps += night.steps
            test = history.rows[16:]
            chosen += _loss(night.best[3],test)
            for gene,p in zip(group,night.proposals,strict=True):
                key = gene,i
                value = _loss(p[3],test)
                if known.setdefault(key,value)!=value:
                    raise ValueError('non-repeatable method')
                totals[gene] += known[key]
        return totals,chosen

    created = set(pop)
    for _ in range(6):
        ratings,error = evaluate(pop,0,16)
        ranking = sorted(pop,key=lambda method:(ratings[method],len(method),method))
        if random_parents:
            # Keep variation independent of the rewards in this arm.
            ranking = list(pop)
            rng.shuffle(ranking)
        parents = ranking[:4]
        children = []
        for attempt in range(256):
            new = child(rng.choice(parents),rng.choice(parents),rng)
            if new not in created:
                created.add(new)
                children.append(new)
            if len(children)==4:
                break
        if len(children)!=4:
            raise RuntimeError('no fresh program within budget')
        rounds.append((tuple((p,ratings[p]) for p in pop),error,tuple(parents),tuple(children)))
        pop = tuple(parents+children)
    # The last four offspring also have to compete before deployment.
    ratings,_ = evaluate(pop,0,16)
    if not random_parents:
        pop = tuple(sorted(pop,key=lambda p:(ratings[p],len(p),p)))
    old = evaluate(START,16,24)[1]
    new = evaluate(pop,16,24)[1]
    return Learning(pop,pop if new<old else START,(old,new),tuple(rounds),steps,proposals)


def assess(history,pop,bank,seed):
    """One private retrospective offer. Growth owns all 24 questions."""
    dream = history.imagine(pop,bank,seed)
    nominee = dream.best[3]
    awake = _local(history.pool,history.rows[:16])
    local = _local(history.pool,history.rows)
    later = history.rows[16:]
    losses = _loss(awake,later),_loss(nominee,later)
    use = losses[1]<losses[0] and _loss(nominee,history.rows)<=1
    return dict(awake=awake,local=local,imagined=nominee,head=nominee if use else local,
                adopted=use,losses=losses,program=pop[dream.best[2]],sources=dream.best[4],
                steps=dream.steps)
