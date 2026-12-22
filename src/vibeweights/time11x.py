"""Budgeted rehearsal decisions based only on previously observed probe errors."""
from random import Random

ARMS = ('adaptive', 'cyclic', 'uniform', 'random', 'repeat', 'late', 'paced')
BLOCKS = 64
BUDGET = 64
CAP = 4


def allocation(mode, block, remaining, errors, seed):
    """Spend 0..4 updates, reserving feasibility for all remaining blocks."""
    if mode not in ARMS or not 0 <= block < BLOCKS:
        raise ValueError('invalid allocation request')
    future = BLOCKS - block - 1
    minimum = max(0, remaining - CAP * future)
    maximum = min(CAP, remaining)
    if mode == 'adaptive':
        # Compare only earlier probes; current/final checks never choose their own practice.
        previous = errors[-1] if errors else 0.5
        target = 2 if previous >= .35 else (1 if previous >= .15 else 0)
    elif mode == 'late':
        target = CAP if block >= BLOCKS-BUDGET//CAP else 0
    elif mode == 'paced':
        target = round(remaining/(future+1))
        if len(errors) >= 2:
            delta = errors[-1] - sum(errors[:-1])/(len(errors)-1)
            target += int(delta > .04)-int(delta < -.04)
    elif mode == 'cyclic':
        target = 4 if block % 4 == 3 else 0
    elif mode in ('uniform', 'repeat'):
        target = 1
    else:
        target = Random(f'{seed}/allocation/{block}').randrange(3)
    return max(minimum, min(maximum, target))
