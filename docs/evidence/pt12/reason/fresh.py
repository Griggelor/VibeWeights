"""Additional independent lengths for learning from delayed confirmation."""
from random import Random


def new_pairs():
    rng = Random(1212301)
    for n in (7,13,31):
        for i in range(64):
            short = rng.randrange(1,n) if i%2 else n
            pair = [str(rng.randrange(10**(size-1),10**size)) for size in (n,short)]
            yield tuple(pair[::-1] if i%4==1 else pair)


def split(samples,seed):
    return Random(1212302+seed).sample(samples,8)
