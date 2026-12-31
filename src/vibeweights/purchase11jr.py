"""Pay only for newly requested experts, then decide on subsequent batches."""
from hashlib import sha256
from random import Random

import numpy as np

from . import experts11jg as jg, portable11jg as wire

SIZES = (1, 3, 5, 10, 20, 45)


def rankings(seed, confusion):
    options = jg.requests(confusion)
    errors = confusion.astype(np.int64)
    both = errors+errors.T
    tasks = options['all45']

    def key(t):
        a, mask = t
        return -int(both[a, mask.bit_length()-1]), a, mask

    cycle = []
    for gap in range(1, 6):
        for i in range(5 if gap == 5 else 10):
            a, b = sorted((i, (i+gap) % 10))
            cycle.append((a, 1 << b))
    return dict(ranked=tuple(sorted(tasks, key=key)), cycle=tuple(cycle),
                random=tuple(Random(f'jr-order-{seed}').sample(tasks, 45)), jg=options['learn2'])


def replace_local(packet, revised):
    d, duties, bank = wire.decode(packet, b'JG1D')
    return wire.encode(b'JG1D', d, duties, np.vstack((revised, bank[10:])))


def buy(packet, additions, supplier):
    """The supplier sees only the incremental request and sends two paid answers."""
    d, previous, rows = wire.decode(packet, b'JG1D')
    if set(previous).intersection(additions) or len(previous)+len(additions) > 45:
        raise ValueError('repeated or excessive purchase')
    query = wire.encode(b'JG1Q', d, additions)
    answers = supplier(query)
    receiver = jg.Receiver(query, answers)
    if len(answers) != 2:
        raise ValueError('two independent slots required')
    batch = receiver.fuse(rows[:10])[0]
    _, duties, bank = wire.decode(batch, b'JG1D')
    current = wire.encode(b'JG1D', d, previous+duties, np.vstack((rows, bank[10:])))
    cost = 2*len(query)+sum(map(len, answers))
    return current, dict(bytes=cost, sent=[sha256(blob).hexdigest() for blob in (query, *answers)])


def purchase(own, tasks, images, feedback, supplier, policy):
    if policy not in ('once', 'adaptive', 'strict'):
        raise ValueError('invalid buying rule')
    if policy != 'once' and set(wire.valid_tasks(tasks)) != set(jg.requests(np.zeros((10, 10), int))['all45']):
        raise ValueError('full canonical ranking required')
    packet = wire.encode(b'JG1D', own.shape[1]-1, (), own)
    local = wire.apply(packet, images)[:, 4]
    sizes = SIZES if policy != 'once' else ((len(tasks),) if tasks else ())
    history = []
    previous = 0
    for limit in sizes:
        packet, record = buy(packet, tasks[previous:limit], supplier)
        trace = wire.apply(packet, images)
        if previous == 0:
            # Commit actual first-stage answers before feedback can be read.
            labels = feedback(trace[:, 4].tobytes())
            _, labels = jg.classroom(images, labels)
            old = int(np.sum(local == labels))
        hit = int(np.sum(trace[:, 4] == labels))
        delta = hit-old
        history.append(dict(record, count=limit, hit=hit, delta=delta,
                            route=sha256(trace.tobytes()).hexdigest()))
        if policy == 'once' or delta < 0 or (policy == 'strict' and delta == 0):
            break
        previous, old = limit, hit
    return packet, history
