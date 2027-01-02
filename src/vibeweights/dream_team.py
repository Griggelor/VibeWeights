"""Offline evolution using the marginal contribution to a set of explanations."""
from functools import lru_cache
from random import Random

from .dream_cycle import _local, _loss
from .dream_search import START, child, sleep


def vote(local, candidates):
    """One vote per distinct mask. Tie goes to the private local learner."""
    weights = {}
    for mask,error in candidates:
        weights[mask] = 1 << (24-error)
    # Summation in the integer domain. No duplicate or confidence by repetition.
    total = sum(weights.values())
    result = 0
    for bit in range(64):
        balance = 2*sum(w for m,w in weights.items() if m & (1<<bit))-total
        if balance>0 or (balance==0 and local & (1<<bit)):
            result |= 1<<bit
    return result


def _panel(history,bank,seed,pop,n):
    prefix = history.rows[:n]
    local = _local(history.pool,prefix)
    free = set(history.pool)-set(dict(prefix))
    night = sleep(pop,bank,prefix,free,local,seed)
    members = {gene:(p[3],p[0]) for gene,p in zip(pop,night.proposals,strict=True)}
    return (local,_loss(local,prefix)),members,night.steps


def predict_team(history,bank,seed,pop,n):
    if n not in (16,24):
        raise ValueError('unsupported comparison point')
    local,members,steps = _panel(history,bank,seed,pop,n)
    return vote(local[0],[local,*members.values()]),steps


def improve(archive,bank,seed,*,random_replacement=False):
    """Recombine programs on old lessons. No callbacks and no exam inputs.

    The search cache is scoped to this call. Store raw proposals to avoid
    scoring the same rule differently when it moves to another program slot.
    """
    archive = tuple(archive)
    if len(archive)!=24 or len({tuple(sorted(x.rows)) for x in archive})!=24:
        raise ValueError('expected 24 distinct archived lessons')
    steps = 0
    rng = Random(seed)
    cohort = START
    produced = set(START)
    generations = []
    table = [{} for _ in archive]
    locals_ = {}

    def add(pop,subset):
        nonlocal steps
        for i in subset:
            ref,group,cost = _panel(archive[i],bank,seed+i,pop,16)
            steps += cost
            locals_[i] = ref
            for gene,pair in group.items():
                if table[i].setdefault(gene,pair)!=pair:
                    raise ValueError('proposal changed between cohorts')

    @lru_cache(maxsize=4096)
    def loss(i,team):
        local = locals_[i]
        chosen = vote(local[0],[local,*(table[i][p] for p in team)])
        return _loss(chosen,archive[i].rows[16:])

    def cost(team,subset=range(16)):
        return sum(loss(i,team) for i in subset)

    add(START,range(16))
    initial = cost(START)
    for _ in range(6):
        group = []
        for attempt in range(256):
            new = child(rng.choice(cohort),rng.choice(cohort),rng)
            if new not in produced:
                produced.add(new)
                group.append(new)
            if len(group)==4:
                break
        if len(group)!=4:
            raise RuntimeError('offspring budget exhausted')
        add(tuple(group)+cohort[:4],range(16))
        moves = []
        for new in group:
            alternatives = [cohort[:k]+(new,)+cohort[k+1:] for k in range(len(cohort))]
            before = cost(cohort)
            if random_replacement:
                best = rng.choice(alternatives)
            else:
                best = min([cohort,*alternatives],key=cost)
            removed = next((p for p in cohort if p not in best),None)
            moves.append((new,removed,before,cost(best)))
            cohort = best
        generations.append(moves)
    # All decisions above are final before the eight separate histories open.
    hold = range(16,24)
    add(START,hold)
    add(cohort,hold)
    checks = cost(START,hold),cost(cohort,hold)
    return dict(initial=initial,final=cost(cohort),steps=steps,moves=generations,
                proposed=cohort,released=cohort if checks[1]<checks[0] else START,
                validation=checks)
