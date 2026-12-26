"""Experimental, opt-in readout adaptation. No persistence in the original Pocket."""
import hashlib

import numpy as np

if __package__:
    from .sensor11bm import Sensor
else:
    from sensor11bm import Sensor


def _fit(ear, audio, targets, selected, guard):
    if not len(audio) or len(targets) != len(audio):
        raise ValueError("one observation per sound required")
    heard = ear.scores(audio).argmax(1)
    n = int(selected.sum())
    agreed = int(np.sum((heard == targets) & selected))
    blocked = not n or (guard and (2*n < len(audio) or 5*agreed < 3*n))
    info = dict(eligible=n, agreed=agreed, blocked=blocked, used=0 if blocked else n)
    if blocked:
        return ear, info
    a, b, start, bias = ear.weights
    h = np.tanh(np.asarray(audio, dtype=np.float32)[selected] @ a + b)
    w, d = start.copy(), bias.copy()
    labels = targets[selected]
    for _ in range(40):
        logits = h @ w + d
        p = np.exp(logits - logits.max(axis=1, keepdims=True))
        grad = p / p.sum(axis=1, keepdims=True)
        grad[np.arange(n), labels] -= 1
        grad /= n
        w -= .25*(h.T @ grad + .05*(w - start))
        d -= .25*(grad.sum(axis=0) + .05*(d - bias))
    w.flags.writeable = d.flags.writeable = False
    return Sensor((a, b, w, d)), info


def adapt(pocket, audio, images, *, guard=True):
    """Use only the model's own confident image votes for the paired audio."""
    ear = pocket._sensors["speech"]
    votes = pocket._sensors["digits"].scores(images)
    return _fit(ear, audio, votes.argmax(1), votes.max(1) >= .95, guard)


def audio_only(ear, audio):
    votes = ear.scores(audio)
    return _fit(ear, audio, votes.argmax(1), votes.max(1) >= .95, False)


def instructed(ear, audio, labels):
    """Separate supervised comparator, never called during paired adaptation."""
    labels = np.asarray(labels)
    if (labels.ndim != 1 or labels.dtype.kind not in "iu" or
            np.any(labels < 0) or np.any(labels >= ear.weights[3].size)):
        raise ValueError("invalid supervision")
    return _fit(ear, audio, labels, np.ones(len(labels), dtype=bool), False)


def encode(ear):
    """Exact 4-bit first layer plus the new FP32 readout. No donor readout."""
    a, b, w, d = ear.weights
    if tuple(x.shape for x in ear.weights) != ((480, 80), (80,), (80, 10), (10,)):
        raise ValueError("expected AY speech shapes")
    if any(x.dtype != np.float32 or not np.isfinite(x).all() for x in ear.weights):
        raise ValueError("expected finite float32")
    # Every active AY speech column has an integer of magnitude one.
    scale = np.min(np.where(a != 0, np.abs(a), np.inf), axis=0)
    scale[~np.isfinite(scale)] = 1
    code = np.rint(a / scale)
    if np.max(np.abs(code)) > 7 or not np.array_equal(scale * code, a):
        raise ValueError("first layer is not representable")
    u = (code.ravel() + 7).astype(np.uint8)
    body = b"VWC1" + (u[::2] | (u[1::2] << 4)).tobytes()
    body += b"".join(v.astype("<f4").tobytes() for v in (scale, b, w, d))
    return body + hashlib.sha256(body).digest()


def decode(blob):
    if (not isinstance(blob, bytes) or len(blob) != 23116 or blob[:4] != b"VWC1" or
            hashlib.sha256(blob[:-32]).digest() != blob[-32:]):
        raise ValueError("damaged ear")
    packed = np.frombuffer(blob, np.uint8, 19200, offset=4)
    code = np.column_stack((packed & 15, packed >> 4)).reshape(480, 80)
    params = np.frombuffer(blob, "<f4", 970, offset=19204)
    scale, b, w, d = np.split(params, [80, 160, 960])
    if code.max() > 14 or not np.isfinite(params).all() or np.any(scale <= 0):
        raise ValueError("invalid ear parameters")
    with np.errstate(over="raise"):
        a = (code.astype(np.float32) - 7) * scale
    a.flags.writeable = False
    return Sensor((a, b, w.reshape(80, 10), d))


def damped(ear, adapted):
    """Exploratory half update on the same hidden representation."""
    if not all(np.array_equal(a, b) for a, b in zip(ear.weights[:2], adapted.weights[:2])):
        raise ValueError("different feature space")
    w, d = (a + .5*(b-a) for a, b in zip(ear.weights[2:], adapted.weights[2:]))
    w.flags.writeable = d.flags.writeable = False
    return Sensor((*ear.weights[:2], w, d))
