"""Portable two-source consent and margin decisions. Integer-valued exact scores."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import portable11jg as wire
else:
    from . import portable11jg as wire

OPTIONS = ('quarter', 'half', 'eighth', 'always', 'never')
NAMES = ('own', 'two', 'three', 'four', 'candidate', 'learned', 'matched',
         'agree', 'fixed_agree', 'fixed')
PAIRS = {(i, 1 << j) for i in range(10) for j in range(i+1, 10)}


def encode(own, offers, selected):
    if (type(offers) is not tuple or len(offers) not in (1, 2) or
            type(selected) is not tuple or len(selected) != 2 or
            any(type(i) is not int or i not in range(5) for i in selected)):
        raise ValueError('invalid slots or option')
    local = wire.encode(b'JG1D', own.shape[1]-1, (), own)
    body = b'KE01'+bytes((len(offers), *selected))+local+b''.join(offers)
    packet = body+sha256(body).digest()
    decode(packet)
    return packet


def decode(packet):
    if (type(packet) is not bytes or len(packet) < 79 or packet[:4] != b'KE01'
            or sha256(packet[:-32]).digest() != packet[-32:]):
        raise ValueError('damaged KE packet')
    n, chosen, plain = packet[4:7]
    dim = int.from_bytes(packet[11:13], 'little')
    start = 7+40+40*(dim+1)
    size = 70+40*(dim+1)
    if n not in (1, 2) or max(chosen, plain) >= 5 or len(packet) != start+n*size+32:
        raise ValueError('invalid KE dimensions or option')
    d, duties, own = wire.decode(packet[7:start], b'JG1D')
    if duties or d != dim:
        raise ValueError('not a local head')
    offers = [wire.decode(packet[i:i+size], b'JG1A') for i in range(start, start+n*size, size)]
    tasks = offers[0][1]
    if (len(tasks) != 10 or not set(tasks).issubset(PAIRS)
            or any((k, t) != (dim, tasks) for k, t, _ in offers)):
        raise ValueError('incompatible offers')
    return own, tasks, [v for _, _, v in offers], chosen, plain


def options(packet, images):
    own, tasks, banks, _, _ = decode(packet)
    x = wire.pixels(images)
    if x.shape[1]+1 != own.shape[1]:
        raise ValueError('dimension mismatch')
    rows = np.vstack([own, *banks])
    # Each partial sum is below 2**50. All later comparisons use signed int64.
    scores = (x.astype(float) @ rows[:, :-1].T + rows[:, -1]).astype('i8')
    local = scores[:, :10]
    ranking = np.argsort(-local, axis=1, kind='stable')
    margins = scores[:, 10:].reshape(len(x), len(banks), 10)
    table = np.full((10, 10), -1)
    for i, (a, bits) in enumerate(tasks):
        b = bits.bit_length()-1
        table[a, b] = table[b, a] = i
    first = ranking[:, 0]
    best = first.copy()
    choices = [first]
    for stage in range(1, 4):
        rival = ranking[:, stage]
        row = table[best, rival]
        ids = np.flatnonzero(row >= 0)
        values = margins[ids, :, row[ids]]
        reverse = rival[ids] < best[ids]
        change = (values.sum(1) < 0) != reverse
        if stage == 2:
            agreement = np.zeros(len(x), bool)
            if len(banks) == 2:
                agreement[ids] = np.all((values < 0) != reverse[:, None], axis=1)
        best[ids[change]] = rival[ids[change]]
        choices.append(best.copy())
    span = local.max(1)-local.min(1)
    gap = local.max(1)-local[np.arange(len(x)), ranking[:, 2]]
    gates = [gap*k <= span for k in (4, 2, 8)] + [np.ones(len(x), bool), np.zeros(len(x), bool)]
    for consent in (agreement, True):
        for gate in gates:
            choices.append(np.where(gate & consent, choices[2], choices[1]))
    return np.column_stack(choices).astype('u1')


def choose(trace, labels):
    if (type(trace) is not np.ndarray or trace.shape != (60, 14) or trace.dtype != np.uint8
            or trace.max() > 9 or type(labels) is not np.ndarray or labels.shape != (60,)
            or labels.dtype.kind not in 'iu' or labels.min() < 0 or labels.max() > 9):
        raise ValueError('incomplete calibration')
    hits = (trace[:, 4:] == labels[:, None]).sum(0).reshape(2, 5)
    return tuple(map(int, hits.argmax(1))), hits.tolist()


def apply(packet, images):
    if packet[:4] == b'JG1D':
        _, tasks, _ = wire.decode(packet, b'JG1D')
        if tasks:
            raise ValueError('nonlocal fallback')
        return np.repeat(wire.apply(packet, images)[:, :1], len(NAMES), axis=1)
    chosen, plain = decode(packet)[-2:]
    trace = options(packet, images)
    return trace[:, [0, 1, 2, 3, 4+chosen, 9+plain, 9+chosen, 7, 4, 9]]


if __name__ == '__main__':
    data = np.load('exam.npy', allow_pickle=False)
    for _ in range(int(sys.argv[1])):
        n = int.from_bytes(sys.stdin.buffer.read(4), 'little')
        if not 0 < n <= 130000:
            raise ValueError('bad frame length')
        head = sys.stdin.buffer.read(n)
        if len(head) != n:
            raise ValueError('incomplete frame')
        sys.stdout.buffer.write(apply(head, data).tobytes())
    if sys.stdin.buffer.read(1) or any(m.startswith('vibeweights') for m in sys.modules):
        raise ValueError('trailing input or project loaded')
