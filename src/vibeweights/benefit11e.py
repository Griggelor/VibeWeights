"""PT11E. Compare two pre-update predictions on the same local observations."""
from math import fsum

from .school10 import require

_BATCH = 8
_WINDOW = 3
_SCALE = 10**9
_THRESHOLD = _WINDOW * _BATCH * _SCALE // 1000


def score(own, peer, labels):
    """Positive if peer practice reduced summed Brier loss. Round only once."""
    for predictions in (own, peer):
        require(type(predictions) in (list, tuple) and len(predictions) == _BATCH and
                all(type(p) in (int, float) and 0 <= p <= 1 for p in predictions),
                "expected eight probabilities")
    require(type(labels) in (list, tuple) and len(labels) == _BATCH and
            all(type(y) is int and y in (0, 1) for y in labels), "expected eight labels")
    gain = fsum((a-y)**2 - (b-y)**2 for a,b,y in zip(own, peer, labels, strict=True))
    return round(gain * _SCALE)


def use_peer(history):
    """Only completed earlier rounds count, including losses in the window."""
    require(type(history) in (list, tuple) and
            all(type(s) is int and abs(s) <= _BATCH*_SCALE for s in history),
            "invalid Brier score history")
    recent = history[-_WINDOW:]
    return (len(recent) == _WINDOW and sum(s > 0 for s in recent) >= 2
            and sum(recent) > _THRESHOLD)
