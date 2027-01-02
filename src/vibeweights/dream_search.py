"""Private, label-free search after waking observations, followed by external credit."""
from dataclasses import dataclass
from random import Random

from .dream_ops import OPS, apply, basis
from .dream_read import predict

# A genome is a sequence of instructions, not an identifier of a fixed strategy.
START = (('permute',), ('flip','permute'), ('or',), ('and',), ('xor',),
         ('branch',), ('majority',), ('simplify','negate'))
TRIALS = 96
COMBINE = {'and','or','xor','branch','majority'}


def _valid(gene):
    return type(gene) is tuple and bool(gene) and all(op in OPS for op in gene)


def check(pop):
    if (type(pop) is not tuple or len(pop)!=len(START) or not all(map(_valid,pop))
            or len(set(pop))!=len(pop)):
        raise ValueError('invalid population')


def _score(mask, seen, ones):
    # Low edge count breaks ties in favour of smoother predictions.
    changes = sum(((mask ^ (mask << step)) & axis).bit_count()
                  for step,axis in zip((32,16,8,4,2,1),basis(),strict=True))
    return ((mask ^ ones) & seen).bit_count(),changes


def evidence(rows):
    seen = ones = 0
    for x,y in rows:
        predict(0,x)
        bit = 1 << int(x,2)
        if type(y) is not int or y not in (0,1) or seen & bit:
            raise ValueError('invalid evidence')
        seen |= bit
        ones |= y*bit
    return seen,ones


@dataclass(frozen=True)
class Dream:
    population: tuple
    proposals: tuple
    questions: tuple
    size: int
    steps: int
    recalled: tuple
    seen: int

    @property
    def best(self):
        return min(self.proposals,key=lambda item:item[:3])


def sleep(population, memories, rows, available, local, seed):
    """No examiner, checks, exam inputs or task metadata enter the search.

    Proposal fields: training errors, edge count, slot, prediction, source ids.
    Every slot makes the same number of proposals. All forecasts are frozen.
    """
    check(population)
    rows = tuple(rows)
    if not rows:
        raise ValueError("missing observations")
    seen,ones = evidence(rows)
    predict(local,'000000')
    available = sorted(available)
    for x in available:
        predict(0,x)
    if (len(available)<4 or len(set(available))!=len(available)
            or set(available).intersection(x for x,_ in rows)):
        raise ValueError('invalid questions')
    archive = {}
    for key,m in sorted(memories.items()):
        predict(m,'000000')
        archive.setdefault(m,(key,))
    # Deduplicate equivalent memories. Prefer explanations with fewer errors,
    # but retain exploration of memory that seems unrelated before transformation.
    ranked = sorted(archive,key=lambda m:(_score(m,seen,ones),m))
    pool = [(m,archive[m]) for m in ranked]
    base = [(local,())]+[(m,()) for m in basis()]
    proposals,unique = [],set()
    steps = 0
    for slot,gene in enumerate(population):
        rng = Random(f'{seed}|{gene}')
        candidates = {}
        def source():
            if pool and rng.randrange(3):
                limit = len(pool) if rng.randrange(3)==0 else min(3,len(pool))
                return pool[rng.randrange(limit)]
            return rng.choice(base)
        for _ in range(TRIALS):
            a,ids = source()
            for op in gene:
                b = 0
                if op in COMBINE:
                    b,other = source()
                    ids = tuple(sorted(set(ids+other)))
                if op in ('count','threshold'):
                    ids = ()
                a = apply(op,a,b,rng)
                steps += 1
            candidates.setdefault(a,ids)
        unique.update(candidates)
        best = min(candidates,key=lambda m:(_score(m,seen,ones),m))
        proposals.append((*_score(best,seen,ones),slot,best,candidates[best]))
    # Competing predictions are tested where they disagree. No duplicated
    # rule can inflate its own support. Spread tied probes over the cube.
    guesses = sorted({local,*(p[3] for p in proposals)})
    lead = min(proposals,key=lambda p:p[:3])[3]
    chosen = []
    anchors = [int(x,2) for x,_ in rows]
    def challenge(x):
        j = int(x,2)
        votes = sum((h>>j)&1 for h in guesses)
        return (((local^lead)>>j)&1,min(votes,len(guesses)-votes),
                min((a^j).bit_count() for a in anchors))
    for _ in range(4):
        x = max(available,key=challenge)
        chosen.append(x)
        anchors.append(int(x,2))
        available.remove(x)
    return Dream(population,tuple(proposals),tuple(chosen),len(unique),steps,
                 tuple(archive[m][0] for m in ranked[:3]),seen)


def child(a,b,rng):
    # Splice two sequences, then insert, delete or replace one instruction.
    gene = list(a[:rng.randrange(1,len(a)+1)]+b[rng.randrange(len(b)+1):])
    i = rng.randrange(len(gene))
    kind = rng.randrange(3)
    if kind==0 and len(gene)>1:
        gene.pop(i)
    elif kind==1:
        gene.insert(i,rng.choice(OPS))
    else:
        gene[i] = rng.choice(OPS)
    # Generators discard the accumulator. Do not select or execute dead
    # prefixes as if they were newly learned behaviour.
    for pos in reversed(range(len(gene))):
        if gene[pos] in ('count','threshold'):
            return tuple(gene[pos:])
    return tuple(gene)


def evolve(dream, feedback, scores, seed, mode='learn'):
    """Only outcomes arriving after sleep pay for a gene. Never exam results."""
    if mode not in ('learn','fixed','random'):
        raise ValueError('invalid policy')
    if len(feedback)!=8 or tuple(x for x,_ in feedback[:4])!=dream.questions:
        raise ValueError('missing future observations')
    if evidence(feedback)[0] & dream.seen:
        raise ValueError("feedback already used for learning")
    pop = dream.population
    # Discount past evidence. A newly created program must earn its own credit.
    credit = {}
    for gene,proposal in zip(pop,dream.proposals,strict=True):
        loss = [int(predict(proposal[3],x)!=y) for x,y in feedback]
        payoff = 12-2*(sum(loss[:4])+2*sum(loss[4:]))
        credit[gene] = scores.get(gene,0)*3//4 + payoff
    if mode=='fixed':
        return pop,credit
    rng = Random(seed)
    order = list(pop)
    if mode=='random':
        rng.shuffle(order)
    else:
        order.sort(key=lambda g:(-credit[g],len(g)))
    parents = order[:len(pop)//2]
    next_pop = list(parents)
    for _ in range(128):
        p = child(rng.choice(parents),rng.choice(parents),rng)
        if p not in pop and p not in next_pop:
            next_pop.append(p)
        if len(next_pop)==len(pop):
            break
    if len(next_pop)!=len(pop):
        raise RuntimeError('offspring budget exhausted')
    return tuple(next_pop),{p:credit[p] for p in parents}
