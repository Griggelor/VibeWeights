"""Private PT11BD readout. Inference uses only frozen BB and one residual matrix."""
import hashlib
import json
import math
from pathlib import Path
import sys

if __package__:
    from .child11ba import Child, features
    from .compiler11bb import decision, point, verify_child
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from child11ba import Child, features
    from compiler11bb import decision, point, verify_child


PARENT = "9b035169e96a8b6bba981fe9b298c2c7f6d7a9ee2004064ce5a73e14460695c5"
EXTENSION = "1a242fbe849179f945c1697fcdaafa618a35f15ffe98e59f70a91958fa98e065"


def load(parent, extension):
    def checked(path, expected):
        raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("PT11BD base revision")
        return raw

    raw = checked(parent, PARENT)
    child = Child(json.loads(raw))
    return child, verify_child(json.loads(checked(extension, EXTENSION)), child, raw)


def observe(child, lesson, text):
    # BB's threshold is observed but this experiment scores forced choices.
    _, slot, _ = decision(child, text, lesson["threshold"])
    scores = [0.] * len(child.names)
    for key, amount in features(text).items():
        if key in child.lexicon:
            scale, weights = child.lexicon[key]
            for i, weight in enumerate(weights):
                scores[i] += amount * scale * weight
    if slot < 0 or slot != max(range(len(scores)), key=scores.__getitem__):
        raise ValueError("missing or inconsistent BB choice")
    norm = math.hypot(*scores)
    return tuple(value / norm for value in scores)


def outcome(child, lesson, slot, args):
    if not 0 <= slot < len(child.names):
        raise ValueError("unknown choice")
    return point(lesson, slot, *args, child)


def _validate(size, weights):
    if len(weights) != size or any(len(row) != size or not all(map(math.isfinite, row))
                                   for row in weights):
        raise ValueError("PT11BD readout")


def _route(child, lesson, x, args, weights):
    scores = [6 * v + math.sumprod(row, x) for v, row in zip(x, weights, strict=True)]
    if not all(map(math.isfinite, scores)):
        raise ValueError("invalid score")
    slot = max(range(len(scores)), key=scores.__getitem__)
    return slot, outcome(child, lesson, slot, args)


def predict_many(child, lesson, requests, matrices):
    # Evaluate all private copies on the same live BB observation, then discard it.
    for weights in matrices:
        _validate(len(child.names), weights)
    result = [[] for _ in matrices]
    for text, args in requests:
        x = observe(child, lesson, text)
        for out, weights in zip(result, matrices, strict=True):
            out.append(_route(child, lesson, x, args, weights))
    return result


def predict(child, lesson, requests, weights):
    return predict_many(child, lesson, requests, [weights])[0]


if __name__ == "__main__":
    def audit(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system", "ctypes.", "import")):
            raise RuntimeError(event)
        if event == "open" and args[0] not in ("protected.json", "extension.json"):
            raise RuntimeError("unexpected input")

    sys.addaudithook(audit)
    base = load("protected.json", "extension.json")
    data = json.load(sys.stdin)
    json.dump(predict_many(*base, data["requests"], data["weights"]),
              sys.stdout, allow_nan=False)
