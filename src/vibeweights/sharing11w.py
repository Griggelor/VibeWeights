"""Private, read-only parameter sharing with per-example rollback."""
from copy import copy
import numpy as np

from .dream11v import paired
from .school10 import require

GROUPS = (('w2', 'b2'), ('w1', 'b1'), ('projection',),
          ('wc', 'bc'), ('wa', 'ba', 'wb', 'gate'))


def view(model):
    """Inference-only view. No Adam history, writes or pointers to a parent."""
    v = copy(model)
    v.params = model.params.copy()
    v.m, v.v = {}, {}
    return v


def successes(model, record):
    x, y = record['ordinary']
    a, b = record['rare']
    return np.concatenate((((model.predict(x) >= .5) == y).all(axis=1),
                           paired(model.predict(a), b)))


def routes(pool, records):
    x, y = (np.stack(items) for items in zip(*(r['cue'] for r in records)))
    losses = []
    for model in pool:
        pred = model.predict(x.reshape(-1, x.shape[-1])).reshape(y.shape)
        losses.append(((pred-y)**2).mean(axis=(1, 2)))
    return np.argmin(losses, axis=0).tolist()


def replace_layers(pool, records):
    """Try nearest previously kept weights. A discarded success vetoes a tie."""
    require(len(pool) == len(records)+1 and records, 'incomplete guards')
    packed = [view(pool[0])]
    owners = [[0]*len(GROUPS)]
    for i, record in enumerate(records, 1):
        original, candidate = pool[i], view(pool[i])
        protected = successes(original, record)
        owner = []
        for g, names in enumerate(GROUPS):
            def distance(j):
                return sum(float(np.sum((packed[j].params[k]-original.params[k])**2))
                           for k in names)
            j = min(range(i), key=distance)
            for k in names:
                candidate.params[k] = packed[j].params[k]
            if (protected & ~successes(candidate, record)).any():
                for k in names:
                    candidate.params[k] = original.params[k]
                owner.append(i)
            else:
                owner.append(owners[j][g])
        require(not (protected & ~successes(candidate, record)).any(), 'local loss')
        packed.append(candidate)
        owners.append(owner)
    return packed, owners


def guard_routes(pool, records, packed, owners):
    """Restore changed winners and displaced originals until all guards pass."""
    reference = routes(pool, records)
    required = [successes(pool[j], r) for r, j in zip(records, reference)]
    restored = set()
    for iteration in range(len(pool)+1):
        choice = routes(packed, records)
        fixes = set()
        losses = 0
        for r, old, a, b in zip(records, required, reference, choice):
            lost = int((old & ~successes(packed[b], r)).sum())
            if lost:
                losses += lost
                fixes.update([a, b])
        if iteration == 0:
            initial = losses
        if not losses:
            return dict(restored=sorted(restored), initial_lost=initial, final_lost=losses,
                        changed_routes=sum(a != b for a, b in zip(reference, choice)))
        fixes = {i for i in fixes if any(o != i for o in owners[i])}
        require(fixes, 'inconsistent rollback')
        for i in fixes:
            packed[i] = view(pool[i])
            owners[i] = [i]*len(GROUPS)
            restored.add(i)
    raise RuntimeError('rollback failed')


def pack(pool, records):
    shared, owners = replace_layers(pool, records)
    guard = guard_routes(pool, records, shared, owners)
    # Copy each retained group exactly once. No reference into the training bank.
    arrays = {}
    for i, model in enumerate(shared):
        for g, names in enumerate(GROUPS):
            for k in names:
                key = (owners[i][g], k)
                if key not in arrays:
                    value = pool[key[0]].params[k].copy()
                    value.flags.writeable = False
                    arrays[key] = value
                require(np.array_equal(model.params[k], arrays[key]), 'wrong weight owner')
                model.params[k] = arrays[key]
        require(set(model.params) == {k for names in GROUPS for k in names}, 'unknown tensor')
    copies = [len(set(col)) for col in zip(*owners)]
    return shared, dict(guard, copies=copies, owners=owners,
                        parameter_bytes=sum(v.nbytes for v in arrays.values()),
                        index_bytes=np.asarray(owners, dtype=np.int32).nbytes)
