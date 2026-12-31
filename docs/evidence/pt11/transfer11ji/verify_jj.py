"""Recompute all JJ histories, class orders, source removals and paired decisions."""
from pathlib import Path
from random import Random
import runpy
import sys

HERE = Path(__file__).resolve().parent
ji = runpy.run_path(str(HERE/'verify_ji.py'))
jd, pairs = ji['jd'], ji['pairs']
arms = [name for name in ji['arms'] if name!='frozen']


def choices(seed,prior):
    orders = dict(none=[])
    start = Random(f'jj-cycle-{seed}').choice(range(10))
    orders['cycle'] = [(start+j)%10 for j in range(8)]
    for way in ('error','least','need'):
        order = []
        for _ in range(8):
            best = None
            for k,(n,_,errors,_,conflicts) in enumerate(prior):
                assigned = order.count(k)
                size = n+assigned
                num, den = ((errors,assigned+1) if way=='error' else
                            (1,size) if way=='least' else
                            (errors+conflicts+1,size*(size+1)))
                if best is None or num*best[1] > best[0]*den:
                    best = num, den, k
            order.append(best[2])
        orders[way] = order
    return orders


def school(data,seed,beta,model):
    x,y,exam,gold = data
    counts = Random(f'jj-size-{seed}').sample([5,9,9,13,13,13,17,17,21,21],10)
    rare = min(range(10),key=counts.__getitem__)
    slots, origins, sources, _ = jd['material'](x,y,seed)
    order = Random(f'jd-mix-{seed}').sample(range(45),45)
    modes = [order.index(j)%7 for j in range(45)]
    given = [ji['offers'](seed,j,sources,k) for j,k in enumerate(modes)]
    cache = {}

    def state(j,sizes,remove):
        counts2 = tuple(sizes[k] for k in pairs[j])
        key = j,counts2
        if key not in cache:
            samples = ji['lessons'](x,slots,origins,j,counts2)
            cache[key] = jd['scenario'](samples,beta)
        rows = given[j][remove:]
        values = ji['heads'](cache[key],rows,model,sum(counts2),retain=True)
        return values,counts2,modes[j],len(rows)

    observations = [[] for _ in counts]
    for j,(a,b) in enumerate(pairs):
        votes = state(j,counts,0)[0][3]
        observations[a].extend(votes[:2])
        observations[b].extend((1-l,1-r) for l,r in votes[2:])
    prior = []
    for n, seq in zip(counts,observations,strict=True):
        if len(seq)!=18:
            raise ValueError('incomplete history')
        left,right = zip(*seq,strict=True)
        prior.append((n,len(seq),sum(left),sum(right),sum(a^b for a,b in seq)))
    orders = choices(seed,prior)
    panels = {}
    for way,requested in orders.items():
        updated = counts.copy()
        for index in requested:
            updated[index] += 1
        for remove in range(3):
            active = [state(j,updated,remove) for j in range(45)]
            panels[f'{way}-{remove}'] = ji['evaluate'](active,origins,exam,gold,rare)
    return dict(seed=seed,slots=ji['digest'](slots),rare=rare,prior=prior,orders=orders,
                own=sum(counts),teachers=sum(len(group[:64]) for group in slots),panels=panels)


def check(raw,path=None):
    name,data,beta,model = ji['prepared'](path,'jj')
    start = {'uci':27640,'fashion':27648,'kmnist':27656}[name]
    manifest = dict(schema='vw-retain-1',published=0,fit=ji['c']['FIT'],prior=jd['FROZEN'],
                    dataset=name,size=len(data[-1]),arms=arms,schools=[])
    ji['verify'](raw,manifest,start,lambda seed: school(data,seed,beta,model))


if __name__ == '__main__':
    if len(sys.argv)>3:
        raise SystemExit('usage: verify_jj.py [record [input_directory]]')
    check((Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'jj.json').read_bytes(),
          sys.argv[2] if len(sys.argv)>2 else None)
