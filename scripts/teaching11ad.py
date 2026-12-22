"""Teacher-side generators. Only words, observations and paid replies reach the pupil."""
from random import Random
import numpy as np
from course11ad import FORMS, VERBS, sample, schedule, answer, targets, initial, predict, tokens

FAMILIES = ('floor','mirror','reverse','double')
# Eight 192-lesson phases. Four focus tasks, four familiar and four interleaved.
FOCUS = ((12,13,14,15),(16,17,18,19),(20,21,22,23),(24,25,26,27),
         (28,29,30,31),(32,33,34,35),(36,37,38,39),(40,41,42,43))


def names(seed):
    known = dict(schedule(seed))
    rng = Random(f'ad/{seed}/words')
    pairs = [(place,v) for place in ('Hof','Dorf','Markt','Strand','Feld','Schule','Brücke','Platz')
             for v in VERBS]
    rng.shuffle(pairs)
    for k in range(12,60):
        place, verb = pairs[k-12]
        known[k] = FORMS[0].format(place=place, verb=verb)
    for k in range(4):
        known[36+k] = known[16+k]
    return known


def phrase(text, j):
    a,b = tokens(text)[:2]
    place,verb = (b,a) if a in VERBS else (a,b)
    return FORMS[j%3].format(place=place.capitalize(), verb=verb)


def order(seed, arm):
    rng = Random(f'ad/{seed}/order')
    familiar = list(range(12))
    for section, focus in enumerate(FOCUS):
        for epoch in range(16):
            if arm == 'repeat':
                unit = familiar.copy()
            else:
                earlier = list(range(12, 12+section*4)) or familiar
                if section >= 6:
                    earlier = [k for k in earlier if k not in range(16, 20)]
                unit = list(focus)+rng.sample(familiar,4)+rng.sample(earlier,4)
            rng.shuffle(unit)
            yield from unit


def truth(x, k, rng):
    if k < 12:
        return answer(x, k)
    c,a,b = x[:,7:].T
    i = k%4
    if k < 16:
        return answer(x, i)
    if 32 <= k < 36:
        u,v,w = x[:,0]-x[:,1], x[:,2]-x[:,6], x[:,5]-x[:,6]
        return ((u+v > 0), (u*w > 0), (v > w+2), (abs(w) < 4))[i].astype(int)
    if k == 43:
        return rng.integers(2, size=len(x))
    p = targets(x, FAMILIES[i])
    if k < 20:
        condition = (b > -.6) & (b < .35+.12*i)
    elif k < 24:
        condition = ((abs(a)<.7), (abs(a)<.7), (c>-.9)&(c<.45), (c>-.9)&(c<.45))[i]
    elif k < 28:
        condition = ((a-.75*c > .3), (b*c < -.1), (a+b > -.2), (a*b > .4))[i]
    elif k < 32:
        condition = (abs(a)<.7) ^ (c > -.5+.25*i)
    elif k < 40:
        condition = (b > .35+.12*i) & (b < 1.65)
    elif k < 44:
        condition = ((a+b>0) ^ (c<0), (b*c<0) ^ (a>.4), abs(c-b)<.7)[i]
    elif k < 48:
        condition = (b > -.85+.1*i) & (b < .8)
    elif k < 52:
        condition = (a*b+c > .1*i)
    elif k < 56:
        condition = (a-c > -.3+.15*i) ^ (b > .2)
    else:
        condition = ((a*a+b*b < 1.2), (a*b*c > 0), (abs(b+c) < .6), (c > a) & (c > b))[i]
    return p ^ condition


class Teacher:
    """Per-line banks of disjoint invariant partitions plus fresh continuous coordinates."""
    def __init__(self, seed, base, paths):
        self.seed, self.base, self.stock = seed, base, paths
        self.names = names(seed)
        self.rules = [v for v in paths if v['kind'] in ('patch','feature')]
        self.bank = {part:np.array(sample(f'ad/{seed}/bank/{part}', part, 2048))
                     for part in ('train','probe','stream','scale','boundary','shift')}

    def draw(self, task, n, key, study=False):
        rng = np.random.default_rng([self.seed, 615, *key.encode()])
        def take(part, count):
            return self.bank[part][rng.choice(2048, count, replace=False)]
        if study:
            assert n == 272
            raw = np.vstack((take('stream',64), take('probe',16), take('train',160), take('scale',32)))
        else:
            raw = take('boundary' if key.startswith('anchor') else 'shift', n)
        x = np.column_stack((raw, rng.normal(size=(len(raw),3))))
        old = predict(initial(self.base, x), x, self.stock)[1]
        return x, old, truth(x, task, rng)

