"""One-bit active learning after detachment. No task name, teacher or answer key."""
from itertools import product
from random import Random

from . import reason12 as r


def population(parent):
    common = set(product(range(-1,5),repeat=4))
    if parent is not None:
        w = parent['linear']
        if len(w)!=4 or any(type(v) is not int or abs(v)>10000 for v in w):
            raise ValueError('initial neuron outside supported range')
        common.update(tuple(v+d for v,d in zip(w,delta))
                      for delta in product((-1,0,1),repeat=4))
    return sorted(common,key=lambda c:(sum(v!=0 for v in c),sum(map(abs,c)),c))


def probes(seed):
    rng = Random(400+seed)
    # Structured and irregular examples of the same width, no exam inputs.
    pairs = [(str(x),str(y)) for x in (100,101,110,111,200,900,999)
             for y in (0,1,9,10,99,111,999)]
    pairs.extend((str(rng.randrange(100,1000)),str(rng.randrange(1000))) for _ in range(31))
    pairs = list(dict.fromkeys(pairs))
    rng.shuffle(pairs)
    return pairs


def simulate(cells,pairs):
    """Vectorized equivalent of reason12.predict for the three-column probes."""
    import numpy as np
    if any(len(x)!=3 or not 1<=len(y)<=3 for x,y in pairs):
        raise ValueError('expected three columns')
    bias,l,r,gain = np.array(cells,dtype=np.int64).T[:,:,None]
    state = answer = 0
    accepts = True
    for i in range(3):
        x,y = np.array([(int(a[2-i]),int(b.zfill(3)[2-i])) for a,b in pairs]).T
        s = bias+l*x+r*y+gain*state
        accepts = accepts & (s>=0)
        state,digit = np.divmod(s,10)
        answer = answer+(10**i)*digit
    return np.where(accepts,state*1000+answer,-1)


def _portable(cells,pairs):
    return [[int(value) if (value:=r.predict({'linear':list(cell)},*pair)) is not None else -1
             for pair in pairs] for cell in cells]


def practice(parent,experience,confirm,seed=0,active=True,budget=24,portable=False):
    """A trusted examiner returns exactly one boolean for the student's own guess."""
    cells = population(parent)
    if type(budget) is not int or budget<0 or type(active) is not bool:
        raise ValueError('bad practice options')
    if not portable:
        import numpy as np
    # Training examples form a bounded prior, never the truth function.
    priority = [min(8,sum(b+l*x+r*y+g*z==target for (x,y,z),target in experience))
                for b,l,r,g in cells]
    if parent is not None:
        priority[cells.index(tuple(parent['linear']))] += 1
    pairs = probes(seed)
    responses = _portable(cells,pairs) if portable else simulate(cells,pairs)
    available = list(range(len(pairs)))
    live = list(range(len(cells)))
    trace = []
    def winner():
        return dict(linear=list(cells[max(live,key=priority.__getitem__)]))
    initial = parent if parent is not None else winner()
    while len(trace)<budget and len(live)>1 and available:
        best = None
        weights = [2**priority[i] for i in live]
        total = sum(weights)
        for j in available:
            if portable:
                mass = {}
                for i,w in zip(live,weights):
                    v = responses[i][j]
                    mass[v] = mass.get(v,0)+w
                offers = [(m*(total-m) if active else m,-v)
                          for v,m in mass.items() if v>=0 and m!=total]
                if not offers:
                    continue
                q,negative = max(offers)
                guess = -negative
            else:
                guesses,idx = np.unique(responses[live,j],return_inverse=True)
                values = np.zeros(len(guesses),dtype=np.int64)
                np.add.at(values,idx,weights)
                quality = values*(total-values) if active else values.copy()
                quality[(guesses<0)|(values==total)] = -1
                g = int(quality.argmax())
                q,guess = int(quality[g]),int(guesses[g])
                if q<0:
                    continue
            if best is None or q>best[0]:
                best = (q,j,guess)
                if not active:
                    break
        if best is None:
            break
        _,j,guess = best
        a,b = pairs[j]
        ok = confirm(a,b,str(guess))
        if type(ok) is not bool:
            raise ValueError('nonbinary judgment')
        live = [i for i in live if bool(responses[i][j]==guess)==ok]
        if not len(live):
            raise ValueError('feedback inconsistent with hypothesis class')
        available.remove(j)
        trace.append(dict(a=a,b=b,guess=str(guess),accepted=ok,remaining=len(live),cell=winner()))
    return dict(initial=initial,count=len(cells),trace=trace)
