"""PT11KP. A third candidate may intervene only according to earlier evidence."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from deployed import consent11ke as ke
else:
    from . import consent11ke as ke


NAMES = ('own', 'two', 'three', 'agree', 'learned', 'price4', 'pooled')
EMPTY = ((0, 0),)*4


def masks(counts):
    """Four bits per rule. Index = 2*both_agree + small_gap."""
    if (type(counts) is not tuple or len(counts) != 4
            or any(type(pair) is not tuple or len(pair) != 2 for pair in counts)
            or any(type(x) is not int or x < 0 for pair in counts for x in pair)):
        raise ValueError('invalid KP history')
    result = []
    for price, pool in [(1, False), (4, False), (1, True)]:
        value = 0
        for i in range(4):
            group = counts[2*(i//2):2*(i//2)+2] if pool else [counts[i]]
            balance = sum(win - price*loss for win, loss in group)
            if balance > 0 or (not balance and i >= 2):
                value |= 1 << i
        result.append(value)
    return bytes(result)


def encode(own, offers, counts=EMPTY):
    if type(offers) is not tuple:
        raise ValueError('expected KP offer tuple')
    if not offers:
        if counts != EMPTY:
            raise ValueError('history without source')
        return ke.wire.encode(b'JG1D', own.shape[1]-1, (), own)
    if len(set(offers)) != len(offers):
        raise ValueError('copied source cannot confirm itself')
    base = ke.encode(own, offers, (0, 0))
    body = b'KP01' + masks(counts) + base
    return body + sha256(body).digest()


def decode(packet):
    if (type(packet) is not bytes or packet[:4] != b'KP01' or len(packet) < 120
            or sha256(packet[:-32]).digest() != packet[-32:]):
        raise ValueError('invalid KP packet')
    gates = packet[4:7]
    if max(gates) > 15 or gates[1] & ~gates[0] or gates[2] not in (0, 3, 12, 15):
        raise ValueError('invalid KP masks')
    base = packet[7:-32]
    _, _, banks, left, right = ke.decode(base)
    if left or right or (len(banks) == 2 and np.array_equal(*banks)):
        raise ValueError('incompatible KE base')
    return base, gates


def _decide(base, gates, images):
    trace = ke.options(base, images)
    two, three, agree, close = trace[:, [1, 2, 7, 9]].T
    # If two == three, all routes coincide and no evidence is counted.
    group = 2*(agree != two) + (close != two)
    choices = [np.where((gate >> group) & 1, three, two) for gate in gates]
    return np.column_stack((trace[:, :3], agree, *choices)), group


def apply(packet, images):
    if type(packet) is bytes and packet[:4] == b'JG1D':
        return ke.apply(packet, images)[:, :len(NAMES)]
    return _decide(*decode(packet), images)[0]


def teach(packet, images, counts, feedback):
    """Seal both alternatives and all decisions before receiving any label."""
    base, gates = decode(packet)
    if gates != masks(counts):
        raise ValueError('KP state mismatch')
    decisions, group = _decide(base, gates, images)
    two, three = decisions[:, 1:3].T
    evidence = sha256(packet + decisions.tobytes() + group.astype('u1').tobytes()).hexdigest()
    labels = feedback(evidence)
    if (type(labels) is not np.ndarray or labels.shape != (len(decisions),)
            or labels.dtype.kind not in 'iu' or labels.min() < 0 or labels.max() >= 10):
        raise ValueError('invalid KP feedback')
    result = []
    for i, (won, lost) in enumerate(counts):
        changed = (group == i) & (two != three)
        result.append((won + int(np.count_nonzero(changed & (three == labels))),
                       lost + int(np.count_nonzero(changed & (two == labels)))))
    return tuple(result), decisions, evidence


if __name__ == '__main__':
    exam = np.load('exam.npy', allow_pickle=False)
    for _ in range(int(sys.argv[1])):
        length = int.from_bytes(sys.stdin.buffer.read(4), 'little')
        if not 0 < length < 130000:
            raise ValueError('invalid KP frame')
        data = sys.stdin.buffer.read(length)
        if len(data) != length:
            raise ValueError('truncated KP frame')
        sys.stdout.buffer.write(apply(data, exam).tobytes())
    if sys.stdin.buffer.read(1) or any(k.startswith('vibeweights') for k in sys.modules):
        raise ValueError('trailing input or project loaded')
