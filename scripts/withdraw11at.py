"""Reconstruct a fixed observation history, censor a paid event and restore it."""
import json
import numpy as np
from life11as import DEST, digest, require, SEEDS
from study11at import DATA
from vibeweights.trust11at import Memory


def replay(heads, events):
    library = np.array(heads)
    memories = [Memory(w) for w in library[:4]]
    for step in events:
        for m in memories:
            m.advance()
        for i, row, answer in step:
            memories[i].observe(row, answer, library)
        for m in memories:
            if len({r for r,_ in m.experiences[-8:]}) == 8 and m.age.max()<8:
                if not (library == m.head.w).all((1,2)).any():
                    library = np.concatenate([library,m.head.w[None]])
    return dict(memory=[m.save() for m in memories],extra=library[len(heads):].tolist())


def check(seed):
    source = json.loads((DEST/f'line{seed}.json').read_text())['state']['heads']
    record = json.loads((DATA/f'line{seed}.json').read_text())['stream']['duplicates']
    events = []
    iters = [iter(m['log']) for m in record['state']['memory']]
    for choice,_,_,reply,*rest in record['log']:
        step = []
        for i, it in enumerate(iters):
            row,y = next(it)
            require(row == rest[i], 'cue mismatch')
            step.append((i,row,y))
        j,r = divmod(choice,8)
        require(next(iters[j]) == [r,reply], 'reply mismatch')
        step.append((j,r,reply))
        events.append(step)
    require(all(next(it,None) is None for it in iters), 'unconsumed evidence')
    t = max(i for i,row in enumerate(record['log']) if row[2] != row[3])
    without = [step[:] for step in events]
    event = without[t].pop()
    removed = replay(source,without)
    require(sum(len(m['log']) for m in removed['memory']) == len(events)*5-1, 'bad removal')
    without[t].append(event)
    restored = replay(source,without)
    require(digest(restored) == digest(record['state']), 'restoration drift')
    return dict(seed=seed, step=t, removed=digest(removed), restored=digest(restored),
                changed=sum(a['head']!=b['head'] for a,b in zip(removed['memory'],restored['memory'])))


if __name__ == '__main__':
    print(json.dumps([check(seed) for seed in SEEDS]))
