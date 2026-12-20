"""Small exact linear associative expert for explicitly typed, local lessons.

The dictionary maps names to basis positions, never packet names to destinations.
Only the two atomic relations can be fitted. Composition is an inference rule.
"""
from dataclasses import dataclass
from hashlib import sha256
import json

from .lesson_de import Lesson, _name

WIDTH = 64
FORMAT = "pt04-walsh-1"
CODES = tuple(tuple((-1 if (i & j).bit_count() % 2 else 1) for j in range(WIDTH))
              for i in range(WIDTH))


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _key(key):
    if (type(key) is not tuple or len(key) != 3 or key[1] not in ("sign", "route")
            or any(type(w) is not str or _name(w) != w for w in (key[0], key[2]))):
        raise ValueError("Ungültige Adresse.")


def _dot(row, x):
    return sum(a * b for a, b in zip(row, x, strict=True))


@dataclass(frozen=True)
class Expert:
    keys: tuple = ()
    labels: tuple = ()
    weights: tuple = ()

    def _read(self, addr):
        if addr not in self.keys:
            return None
        x = CODES[self.keys.index(addr)]
        scores = [_dot(row, x) for row in self.weights]
        if not any(scores):
            return None
        if scores.count(WIDTH) != 1 or any(s not in (0, WIDTH) for s in scores):
            raise ValueError("Uneindeutige Gewichte.")
        return self.labels[scores.index(WIDTH)]

    def answer(self, q: Lesson):
        if q.action != "ask" or q.value is not None:
            raise ValueError("Nur Fragen sind hier zulässig.")
        if q.kind == "journey":
            sign = self._read((q.world, "sign", q.key))
            return None if sign is None else self._read((q.world, "route", sign))
        addr = (q.world, q.kind, q.key)
        _key(addr)
        return self._read(addr)

    def revise(self, item: Lesson):
        addr = (item.world, item.kind, item.key)
        _key(addr)
        target = item.value
        if item.action == "withdraw":
            if target is not None or self._read(addr) is None:
                raise ValueError("Keine aktuelle Zuordnung.")
        elif item.action != "teach" or type(target) is not str or _name(target) != target:
            raise ValueError("Ungültige Lektion.")
        keys, labels, rows = list(self.keys), list(self.labels), list(self.weights)
        if addr not in keys:
            if len(keys) >= WIDTH:
                raise ValueError("Maximal 64 aktive Zuordnungen. Bitte zuerst eine widerrufen.")
            keys.append(addr)
        if target is not None and target not in labels:
            labels.append(target)
            rows.append((0,) * WIDTH)
        i = keys.index(addr)
        x = CODES[i]
        # W is stored in units of 1/WIDTH. Normalized delta rule for each output.
        for j, (label, row) in enumerate(zip(labels, rows, strict=True)):
            error = int(label == target) - _dot(row, x) // WIDTH
            if error:
                rows[j] = tuple(w + error * v for w, v in zip(row, x, strict=True))
        if target is None:
            # Compact the address space without leaving a tombstone in the child.
            last = keys.pop()
            if i < len(keys):
                keys[i] = last
                z = CODES[len(keys)]
                for j, row in enumerate(rows):
                    if _dot(row, z) == WIDTH:
                        rows[j] = tuple(w + u - v for w, u, v in zip(row, x, z, strict=True))
        keep = [j for j, row in enumerate(rows) if any(row)]
        return Expert(tuple(keys), tuple(labels[j] for j in keep), tuple(rows[j] for j in keep))

    def dumps(self):
        data = dict(format=FORMAT, keys=self.keys, labels=self.labels, weights=self.weights)
        return canonical(dict(model=data, sha256=sha256(canonical(data)).hexdigest())) + b"\n"

    @classmethod
    def loads(cls, raw):
        if type(raw) is not bytes or len(raw) > 131072:
            raise ValueError("Ungültige Modellgröße.")
        try:
            obj = json.loads(raw)["model"]
            keys, labels = tuple(map(tuple, obj["keys"])), tuple(obj["labels"])
            w = tuple(map(tuple, obj["weights"]))
            if not (len(labels) == len(w) <= len(keys) <= WIDTH and
                    len(set(keys)) == len(keys) and len(set(labels)) == len(labels) and
                    all(type(s) is str and _name(s) == s for s in labels) and
                    all(len(row) == WIDTH and all(type(v) is int and abs(v) <= WIDTH for v in row)
                        for row in w)):
                raise ValueError
            model = cls(keys, labels, w)
            for k in keys:
                _key(k)
            # Exact canonical re-encoding rejects duplicate keys, alternate formats and bad hashes.
            if model.dumps() != raw:
                raise ValueError
            if set(map(model._read, keys)) != set(labels):
                raise ValueError
            if any(_dot(row, x) for row in w for x in CODES[len(keys):]):
                raise ValueError
            return model
        except (ValueError, KeyError, TypeError, IndexError, RecursionError) as exc:
            raise ValueError("Modellprüfung fehlgeschlagen.") from exc
