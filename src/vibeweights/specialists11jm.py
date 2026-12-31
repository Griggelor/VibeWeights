"""Variable specialist orders and revision after supervised use. Research only."""
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from . import experts11jg as jg
from . import portable11jg as wire


def orders(confusion):
    """Match the paid budget to the observed concentration of mistakes."""
    result = jg.requests(confusion)
    errors = confusion.astype(np.int64)
    both = errors + errors.T
    ranked = sorted(combinations(range(10), 2), key=lambda pair: (-both[pair], pair))
    left = sum(int(both[p]) for p in ranked)
    tasks = tuple((a, 1 << b) for a, b in ranked[:10])
    count = 0
    while left > 0 and count < len(tasks):
        left -= 2 * int(both[ranked[count]])
        count += 1
    result.update(ranked=tasks, sparse=tasks[:count], matched=result['fixed2'][:count])
    return result


def pair(task):
    anchor, mask = task
    if mask.bit_count() != 1:
        raise ValueError('only binary duties support selective withdrawal')
    return tuple(sorted((anchor, mask.bit_length()-1)))


@dataclass(frozen=True, slots=True, init=False)
class Trial:
    """Freeze a real pre-feedback route together with its deployment."""
    packet: bytes
    trace: bytes

    def __init__(self, packet, images):
        # A caller cannot supply a decision or a route on behalf of this packet.
        trace = wire.apply(packet, images).tobytes()
        object.__setattr__(self, 'packet', packet)
        object.__setattr__(self, 'trace', trace)

    @classmethod
    def predict(cls, receiver, before, images):
        if receiver is None:
            packet = wire.encode(b'JG1D', before.shape[1]-1, (), before)
        else:
            packet = receiver.fuse(before)[0]
        return cls(packet, images)

    def revise(self, after, targets, policy='all'):
        """Only deployment is pruned. Original offers remain chargeable."""
        dim, tasks, bank = wire.decode(self.packet, b'JG1D')
        if type(self.trace) is not bytes or not self.trace or len(self.trace) % 5:
            raise ValueError('incomplete feedback route')
        path = np.frombuffer(self.trace, dtype=np.uint8).reshape(-1, 5)
        if (not isinstance(targets, np.ndarray) or targets.shape != (len(path),)
                or targets.dtype.kind not in 'iu' or targets.min() < 0 or targets.max() > 9):
            raise ValueError('invalid feedback')
        if policy not in ('all', 'guard', 'global'):
            raise ValueError('unknown revision policy')
        first, second, n, votes, answer = path.T
        if (np.any(first == second) or max(first.max(), second.max()) > 9 or np.any(n > len(tasks))
                or np.any(votes > n) or np.any(answer != np.where(2*votes > n, second, first))):
            raise ValueError('inconsistent route')
        if policy == 'all':
            keep = list(range(len(tasks)))
        else:
            net = (answer == targets).astype(int) - (first == targets)
            total = int(net.sum())
            scores = np.zeros((10, 10), dtype=int)
            np.add.at(scores, (first, second), net)
            scores += scores.T.copy()

            def approved(task):
                balance = scores[pair(task)]
                if policy == 'global' or balance == 0:
                    return total > 0
                return balance > 0

            keep = [i for i, task in enumerate(tasks) if approved(task)]
        return wire.encode(b'JG1D', dim, tuple(tasks[i] for i in keep),
                           np.vstack((after, bank[10:][keep])))
