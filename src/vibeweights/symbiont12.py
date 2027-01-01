"""PT12 experimental fact student. Fit with NumPy, read with Python -I -S.

The packet contains one shared int16 matrix, dimensions and a checksum. The
model interpolates taught associations, not general knowledge. A separate
output reconstructs withheld random input features to detect unfamiliar keys.
This is a heuristic abstention test, not a proof of membership or privacy.
"""
from hashlib import sha256, shake_256
from pathlib import Path
import re
import struct
import sys
import unicodedata


_HEADER = struct.Struct("<4sII")
_MAGIC = b"VW12"
_DOMAINS = ("capital", "symbol", "german")
_BANKS, _LOCAL, _CHECK = 24, 6, 16
_UNIT = 12288
_MAX_PACKET = 64 * 1024 * 1024
_MAX_KEYS = 2048  # bounded dense Gram matrix in the small pilot
_MIN_SCORE = 0.90


def _canonical(text):
    if not isinstance(text, str):
        raise ValueError("expected text")
    return unicodedata.normalize("NFC", " ".join(text.casefold().split()))


def _features(domain, subject, width):
    """One signed coordinate per bank, plus an independent prediction target."""
    prefix = domain.encode() + b"\x00"
    global_banks = _BANKS - _LOCAL
    raw = shake_256(prefix + subject.encode()).digest(4 * global_banks + _CHECK // 8)
    codes = list(struct.unpack_from(f"<{global_banks}I", raw))
    padded = "^" + subject + "$"
    for j in range(_LOCAL):
        start = j * (len(padded) - 3) // (_LOCAL - 1)
        gram = padded[start:start + 3].encode()
        codes.append(int.from_bytes(shake_256(prefix + gram).digest(4), "little"))
    indices = [i * width + (v >> 1) % width for i, v in enumerate(codes)]
    signs = [1 - 2 * (v & 1) for v in codes]
    check = int.from_bytes(raw[4 * global_banks:], "little")
    return indices, signs, [1 - 2 * ((check >> i) & 1) for i in range(_CHECK)]


def _shape(count, length):
    if not 0 <= count <= _MAX_KEYS or bool(count) != bool(length) or length < 0:
        raise ValueError("invalid PT12 dimensions")
    width = count + 16 if count else 0
    columns = _CHECK + 9 * (length + 1)
    size = _HEADER.size + width * _BANKS * columns * 2 + 32
    if size > _MAX_PACKET:
        raise ValueError("PT12 capacity exceeded")
    return width, columns, size


def _read(packet):
    if type(packet) is not bytes or len(packet) < _HEADER.size + 32:
        raise ValueError("invalid PT12 packet")
    tag, count, length = _HEADER.unpack_from(packet)
    width, columns, size = _shape(count, length)
    if tag != _MAGIC or size != len(packet):
        raise ValueError("invalid PT12 format or size")
    view = memoryview(packet)
    if sha256(view[:-32]).digest() != packet[-32:]:
        raise ValueError("PT12 checksum mismatch")
    return count, length, width, columns, view[_HEADER.size:-32]


def stats(packet):
    count, length, _, _, weights = _read(packet)
    return dict(examples=count, max_answer_bytes=length, parameters=len(weights) // 2,
                packet_bytes=len(packet))


def train(pairs):
    """Fit from the current accepted triples. Conflicting revisions must be resolved first."""
    examples = {}
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 3:
            raise ValueError("expected a domain, subject, answer triple")
        domain, subject, answer = pair
        key = _canonical(domain), _canonical(subject)
        if key[0] not in _DOMAINS or not key[1] or not isinstance(answer, str) or not answer:
            raise ValueError("invalid PT12 example")
        data = answer.encode("utf-8")
        if examples.setdefault(key, data) != data:
            raise ValueError("conflicting PT12 answers")
        if len(examples) > _MAX_KEYS:
            raise ValueError("PT12 training capacity exceeded")
    count = len(examples)
    length = max(map(len, examples.values()), default=0)
    width, columns, _ = _shape(count, length)
    body = _HEADER.pack(_MAGIC, count, length)
    if not count:
        return body + sha256(body).digest()

    import numpy as np

    rows = sorted(examples)
    features = [_features(*key, width) for key in rows]
    targets = np.zeros((count, columns))
    for row, key in enumerate(rows):
        targets[row, :_CHECK] = features[row][2]
        data = examples[key]
        steps = targets[row, _CHECK:].reshape(-1, 9)
        steps[:len(data), 0] = -1
        steps[len(data), 0] = 1  # stop signal, separate from all 256 byte values
        bits = np.unpackbits(np.frombuffer(data, dtype="u1")).reshape(-1, 8)
        steps[:len(data), 1:] = 2.0 * bits - 1

    # Sparse X. Compute W = X.T @ solve(X @ X.T + lambda * I, Y).
    # At inference only W is available. No dual coefficients or examples survive.
    gram = np.eye(count) * 0.01
    indices = np.array([f[0] for f in features])
    signs = np.array([f[1] for f in features])
    for ix, sign in zip(indices.T, signs.T):
        gram += (ix[:, None] == ix) * np.outer(sign, sign)
    dual = np.linalg.solve(gram, targets * _UNIT)
    weights = np.zeros((width * _BANKS, columns))
    for ix, sign, contribution in zip(indices, signs, dual):
        weights[ix] += sign[:, None] * contribution
    np.rint(weights, out=weights)
    if not np.isfinite(weights).all() or np.abs(weights).max() > 32767:
        raise ValueError("PT12 weights out of range")
    body += weights.astype("<i2").tobytes()
    packet = body + sha256(body).digest()
    model = _read(packet)
    for key in rows:
        result, _ = _infer(model, *key)
        if result is None or result.encode() != examples[key]:
            raise ValueError("PT12 quantized training check failed")
    return packet


def _infer(model, domain, subject):
    count, length, width, columns, weights = model
    if not count or domain not in _DOMAINS or not subject:
        return None, 0.0
    indices, signs, check = _features(domain, subject, width)
    read_row = struct.Struct(f"<{columns}h").unpack_from
    rows = [read_row(weights, 2 * i * columns) for i in indices]

    def logit(j):
        return sum(sign * row[j] for sign, row in zip(signs, rows))

    error = max(abs(logit(j) - target * _UNIT) for j, target in enumerate(check))
    score = max(0.0, 1.0 - error / _UNIT)
    if score < _MIN_SCORE:
        return None, score

    output = bytearray()
    for pos in range(length + 1):
        offset = _CHECK + 9 * pos
        stop = logit(offset)
        score = min(score, abs(stop) / _UNIT)
        if score < _MIN_SCORE:
            return None, score
        if stop > 0:
            try:
                return (output.decode("utf-8"), score) if output else (None, 0.0)
            except UnicodeDecodeError:
                return None, 0.0
        value = 0
        for bit in range(1, 9):
            level = logit(offset + bit)
            score = min(score, abs(level) / _UNIT)
            if score < _MIN_SCORE:
                return None, score
            value = (value << 1) | (level > 0)
        output.append(value)
    return None, 0.0


def predict_with_confidence(packet, domain, subject):
    """Return answer or None and the weakest margin, not a calibrated probability."""
    return _infer(_read(packet), _canonical(domain), _canonical(subject))


def predict(packet, domain, subject):
    return predict_with_confidence(packet, domain, subject)[0]


_PATTERNS = (
    ("capital", r"(?:(?:what is|what's) the )?capital of (.+)"),
    ("capital", r"(?:(?:wie heisst|was ist|wie lautet) die )?hauptstadt von (.+)"),
    ("symbol", r"(?:(?:what is|what's) the )?(?:chemical )?symbol (?:for|of) (.+)"),
    ("symbol", r"(?:(?:wie lautet|was ist) das )?(?:chemische )?symbol für (.+)"),
    ("german", r"(?:how do you say (.+) in german|translate (.+) (?:to|into) german)"),
    ("german", r"(?:(?:was heisst|wie sagt man) )?(.+) auf deutsch"),
)


def parse_query(text):
    """Limited surface forms only. Subjects use their training language."""
    query = _canonical(text).removesuffix("?").strip()
    if "?" in query:
        return None
    for domain, pattern in _PATTERNS:
        match = re.fullmatch(pattern, query)
        if match:
            return domain, next(group for group in match.groups() if group)
    return None


def ask(packet, text):
    model = _read(packet)
    query = parse_query(text)
    return _infer(model, *query)[0] if query else None


def main(args):
    if len(args) not in (2, 3):
        raise ValueError('usage: symbiont12.py FILE DOMAIN SUBJECT | FILE "QUESTION"')
    with Path(args[0]).open("rb") as stream:
        packet = stream.read(_MAX_PACKET + 1)
    result = predict(packet, *args[1:]) if len(args) == 3 else ask(packet, args[1])
    sys.stdout.buffer.write(((result if result is not None else "?") + "\n").encode())


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
