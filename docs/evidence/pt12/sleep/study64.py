"""One isolated score pass per seed. The test families never update the policy."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]/'src'),str(HERE)]
from vibeweights import growth12 as g
from vibeweights.dream_search import START,TRIALS
from vibeweights.dream_cycle import Lesson,World
import controls64 as c
import worlds64

SEEDS = (6401,6402,6403)


def save(path,data):
    raw = g.encode(data)+b'\n'
    if path.exists() and path.read_bytes().replace(b'\r\n',b'\n')!=raw:
        raise ValueError(f'changed replay: {path.name}')
    path.write_bytes(raw)


def bill(pool,truth):
    seen = []
    def answer(x):
        if x not in pool or x in seen or len(seen)>=24:
            raise ValueError('invalid question or budget')
        seen.append(x)
        return truth(x)
    return seen,answer


def train(seed,bank,mode):
    world = World(bank,seed,mode)
    history = []
    for key,_,_,pool,_,truth in worlds64.cases('learn'):
        seen,answer = bill(pool,truth)
        before = world.programs
        concept = world.study(key,pool,answer)
        if len(seen)!=24:
            raise ValueError('short lesson')
        history.append(dict(key=key,next=world.programs,adopted=concept.adopted,
                            checks=concept.checks,program=concept.program,
                            sources=concept.sources,changed=len(set(world.programs)-set(before))))
    restored = World.load(world.dump())
    if restored.memories!=world.memories or restored.programs!=world.programs:
        raise ValueError('restart drift')
    # Only the genomes cross into the new tasks, no credit, task IDs or data.
    return restored.programs,history


def perturb(bank,seed):
    rng = Random(seed)
    result = {}
    for k,m in sorted(bank.items()):
        bits = [(m>>i)&1 for i in range(64)]
        rng.shuffle(bits)
        result[k] = sum(v<<i for i,v in enumerate(bits))
    return result


def episode(pool,truth,bank,seed,pop):
    seen,answer = bill(pool,truth)
    lesson = Lesson(pool,bank,seed,pop)
    while (x:=lesson.issue()) is not None:
        lesson.reply(x,answer(x))
    if len(seen)!=24:
        raise ValueError('bad budget')
    result = lesson.result()
    night = lesson.dream
    return dict(concept=vars(result),queries=seen,distinct=night.size,steps=night.steps,
                attempts=TRIALS*len(pop),recalled=night.recalled)


def run(seed,bank):
    programs,history = train(seed,bank,'learn')
    placebo,random_history = train(seed,bank,'random')
    plans = dict(learn=(programs,bank),fixed=(START,bank),random=(placebo,bank),
                 empty=(programs,{}),shuffled=(programs,perturb(bank,seed)))
    data = worlds64.cases('test')
    rows,export = [],[]
    for i,(key,family,_,pool,_,truth) in enumerate(data):
        seen,answer = bill(pool,truth)
        asked,base = c.baseline(pool,answer)
        if asked!=seen or len(seen)!=24:
            raise ValueError('local control mismatch')
        attempts = {}
        heads = {'growth':base}
        for mode,(pop,prior) in plans.items():
            attempt = episode(pool,truth,prior,seed+i,pop)
            attempts[mode] = attempt
            concept = attempt['concept']
            heads[mode] = concept['mask']
            if mode=='learn':
                heads['replay'] = concept['local']
                heads['before'] = concept['awake']
                heads['imagined'] = concept['candidate']
        if len({tuple(a['queries'][:16]+a['queries'][20:]) for a in attempts.values()})!=1:
            raise ValueError('unequal waking or validation sample')
        export.extend(heads.values())
        rows.append(dict(key=key,family=family,attempts=attempts,baseline=asked,
                         heads=heads))
    # No evaluator answer has been requested except the charged lessons.
    cold = iter(c.cold(export))
    summary = {}
    for row,(_,_,_,_,exam,truth) in zip(rows,data,strict=True):
        scores = {}
        for mode in row['heads']:
            out = next(cold)
            pairs = [(out[int(x,2)],truth(x)) for x in exam]
            fp,fn = pairs.count((1,0)),pairs.count((0,1))
            scores[mode] = 32-fp-fn
            total = summary.setdefault(mode,Counter())
            total.update(right=scores[mode],fp=fp,fn=fn)
        row['scores'] = scores
        for mode in scores:
            change = scores['learn']-scores[mode]
            summary[mode].update(better=int(change>0),worse=int(change<0))
    if next(cold,None) is not None:
        raise ValueError('surplus predictions')
    print(seed,{m:s['right'] for m,s in summary.items()},flush=True)
    return dict(seed=seed,history=history,random_history=random_history,
                programs=programs,placebo=placebo,summary=summary,rows=rows)


if __name__=='__main__':
    bank = c.memories()
    for seed in SEEDS:
        save(HERE/f'seed{seed}.json',run(seed,bank))
