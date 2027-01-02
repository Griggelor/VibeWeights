"""Known development lessons only. Invert a cited source without changing the
initial observations, genomes or number of stored masks, then replay the original control.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs'/'evidence'/'pt12'/'sleep'))
from study64 import HERE, World, c, save, worlds64, SEEDS
from vibeweights.dream_search import sleep


def run():
    data = worlds64.cases('learn')
    original = c.memories()
    runs = []
    for seed in SEEDS:
        world = World(original,seed)
        for i,(name,_,_,pool,_,truth) in enumerate(data):
            prior = world.memories
            pop = world.programs
            rows = []
            def answer(x):
                y = truth(x)
                rows.append((x,y))
                return y
            obj = world.study(name,pool,answer)
            if not obj.adopted:
                continue
            available = set(pool)-{x for x,_ in rows[:16]+rows[20:]}
            def proposal(bank):
                return sleep(pop,bank,rows[:16],available,obj.awake,seed+i)
            ref = proposal(prior)
            if ref.best[3]!=obj.candidate or ref.questions!=tuple(x for x,_ in rows[16:20]):
                raise ValueError('replay mismatch')
            for key in obj.sources:
                changed = dict(prior)
                changed[key] ^= (1<<64)-1
                alt = proposal(changed)
                if ref!=proposal(prior):
                    raise ValueError('source restoration failed')
                runs.append(dict(seed=seed,target=name,source=key,program=obj.program,
                    memory_from_course=key not in original,
                    changed_bits=(obj.candidate^alt.best[3]).bit_count(),
                    changed_questions=alt.questions!=ref.questions))
    return runs


if __name__=='__main__':
    rows = run()
    print(rows)
    save(ROOT/'docs'/'PT12N64_SOURCE.json',rows)
