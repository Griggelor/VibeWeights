"""Portable, lossless PT11BM router and numerical heads. Standard library only."""
from collections import Counter
import hashlib
import json
import lzma
import math
from pathlib import Path
import re
import struct
import sys


MAGIC = b"VWBM1"
# Pin the decoded weights, independently of platform-specific XZ output.
STATE = "71ade0a1f105e54e93246d8dc52f1fc51f12ce8cf676029fe586f66cc4581ff9"
LIMIT = 1024 * 1024


def _features(text):
    if not isinstance(text, str) or not 1 <= len(text) <= 500:
        raise ValueError("text")
    counts = Counter()
    words = re.findall(r"[^\W\d_]+", text.casefold())
    for word in words:
        counts["=" + word] += 1.7
        word = "^" + word + "$"
        for n in (3, 4):
            for i in range(len(word) - n + 1):
                counts[word[i:i+n]] += 1 / math.sqrt(n)
    return counts, set(words)


def _scale(code):
    # Nine significant decimal digits and four decades fit into uint32.
    decade, mantissa = divmod(code, 900_000_000)
    return float(f"{mantissa + 100_000_000}e{decade - 12}")


class Compact:
    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            return cls.from_bytes(f.read(LIMIT + 1))

    @classmethod
    def from_bytes(cls, blob):
        if not blob.startswith(MAGIC) or len(blob) > LIMIT:
            raise ValueError("PT11BM format")
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=32 << 20)
        try:
            raw = decoder.decompress(blob[len(MAGIC):], max_length=LIMIT)
        except lzma.LZMAError as error:
            raise ValueError("PT11BM compression") from error
        if not decoder.eof or decoder.unused_data or hashlib.sha256(raw).hexdigest() != STATE:
            raise ValueError("PT11BM state")
        header, keys, body = raw.split(b"\n", 2)
        return cls(json.loads(header), keys.decode().split("\0"), memoryview(body))

    def __init__(self, header, keys, data):
        self.names = tuple(header["names"])
        self.threshold = header["threshold"]
        self.conventions = header["conventions"]
        self._osc = header["osc"]
        self._series = header["series"]
        n = len(keys)
        size = header["scale_count"]
        scales = [_scale(x) for x, in struct.iter_unpack("<I", data[:4*size])]
        data = data[4*size:]
        if size != n:
            scales = [scales[i] for i, in struct.iter_unpack("<H", data[:2*n])]
            data = data[2*n:]
        indices = struct.unpack_from(f"<{n}H", data)
        self._links = dict(zip(keys, zip(scales, indices, strict=True), strict=True))
        width = len(self.names)
        weights = data[2*n:].cast("b")
        self._rows = tuple(weights[i:i+width] for i in range(0, len(weights), width))

    def decision(self, text):
        features, words = _features(text)
        logits = [0.] * len(self.names)
        for feature, count in features.items():
            entry = self._links.get(feature)
            if entry is not None:
                scale, row = entry
                gain = count * scale
                for i, weight in enumerate(self._rows[row]):
                    logits[i] += gain * weight
        if not any(logits):
            return "open", -1, 0.
        slot = max(range(len(logits)), key=logits.__getitem__)
        top = sorted(logits, reverse=True)
        margin = (top[0] - top[1]) / max(1.e-10, math.sqrt(sum(x*x for x in top)))
        ask = margin < self.threshold or len(words.intersection(("x", "y", "z"))) > 1
        return "ask" if ask else "answer", slot, margin

    def choose(self, text):
        return self.decision(text)[1]

    def calculate(self, slot, a, b):
        if not (-1 <= a <= 1 and -1 <= b <= 1):
            raise ValueError("Beide Eingaben müssen zwischen −1 und 1 liegen.")
        key = str(slot)
        if key in self._osc:
            return math.fsum(
                b**d * (c*math.cos(math.pi*(i*a+j*b)) + s*math.sin(math.pi*(i*a+j*b)))
                for i, j, d, c, s in self._osc[key]
            )
        if key not in self._series:
            return None
        matrix = self._series[key]

        def basis(x):
            terms = [1., x]
            while len(terms) < len(matrix):
                terms.append(2*x*terms[-1] - terms[-2])
            return terms
        u, v = basis(a), basis(b)
        return math.fsum(u[i]*v[j]*z for i, row in enumerate(matrix) for j, z in enumerate(row))


def _worker():
    def audit(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system", "ctypes.", "import")):
            raise RuntimeError(event)
        if event == "open" and args[0] != "model.vwb":
            raise RuntimeError("unexpected input")
    sys.addaudithook(audit)
    model = Compact.load("model.vwb")
    data = json.load(sys.stdin)
    routes = [model.decision(text) for text in data["texts"]]
    values = {key: [model.calculate(int(key), *x) for x in data["points"]]
              for key in model.conventions}
    json.dump(dict(routes=routes, values=values), sys.stdout, allow_nan=False)


if __name__ == "__main__":
    _worker()
