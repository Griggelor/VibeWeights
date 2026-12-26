"""Portable PT11BM inference only. No studio, checkpoint, example bank or network."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

if __package__:
    from .compact11bm import Compact, LIMIT
    from .sensor11bm import unpack
else:
    from compact11bm import Compact, LIMIT
    from sensor11bm import unpack


_MAGIC = b"VWP11BM\x01"
# Fixed offsets and identities prevent substitution, including valid but personal VWS1 files.
_SENSORS = {
    "digits": (10779, "0e5b1e3a99475b092a70c3df039403dcc4ee6ec24ced283ded661dbf16f9bc79"),
    "speech": (20363, "cb3f3c50dcdf09fc5d1c977d303fc12842996ee2a9d0e09da0beeac484d36b7b"),
}
_MAX = len(_MAGIC) + sum(size for size, _ in _SENSORS.values()) + LIMIT


def pack(digits, speech, compact):
    blob = _MAGIC + digits + speech + compact
    Pocket.from_bytes(blob)
    return blob


class Pocket:
    @classmethod
    def load(cls, path):
        with Path(path).open("rb") as stream:
            return cls.from_bytes(stream.read(_MAX + 1))

    @classmethod
    def from_bytes(cls, blob):
        if not isinstance(blob, bytes) or len(blob) > _MAX or not blob.startswith(_MAGIC):
            raise ValueError("Ungültiges Pocket-Format")
        offset = len(_MAGIC)
        sensors = {}
        for name, (size, digest) in _SENSORS.items():
            segment = blob[offset:offset+size]
            if sha256(segment).hexdigest() != digest:
                raise ValueError("Falscher Sensorstand")
            sensors[name] = unpack(segment)
            offset += size
        # The compact reader verifies the decoded BA/BB state, size and XZ end.
        return cls(sensors, Compact.from_bytes(blob[offset:]))

    def __init__(self, sensors, compact):
        self._sensors = sensors
        self._compact = compact

    def slots(self):
        return [dict(slot=i, name=name, convention=self._compact.conventions[str(i)])
                for i, name in enumerate(self._compact.names) if str(i) in self._compact.conventions]

    def route(self, text):
        status, slot, margin = self._compact.decision(text)
        return dict(action={"answer": "review", "ask": "ask", "open": "open"}[status],
                    slot=slot if slot >= 0 else None, margin=margin,
                    name=self._compact.names[slot] if slot >= 0 else None)

    def calculate(self, slot, a, b):
        if type(slot) is not int or str(slot) not in self._compact.conventions:
            raise ValueError("Physikslot 38 bis 49 ausdrücklich wählen")
        if any(type(x) not in (int, float) or not -1 <= x <= 1 for x in (a, b)):
            raise ValueError("Zwei normierte Zahlen im Intervall [-1, 1] erforderlich")
        return dict(slot=slot, name=self._compact.names[slot],
                    estimate=self._compact.calculate(slot, a, b))

    def sense(self, name, vector):
        if name not in _SENSORS:
            raise ValueError("Unbekannter Sensor")
        x = np.asarray(vector)
        if x.shape != ((196,) if name == "digits" else (480,)) or x.dtype.kind not in "iuf":
            raise ValueError("Ungültiger Merkmalsvektor")
        if not np.isfinite(x).all() or (name == "digits" and (x.min() < 0 or x.max() > 1)):
            raise ValueError("Ungültige Merkmalswerte")
        p = self._sensors[name].scores(x[None, :])[0]
        return dict(sensor=name, digit=int(p.argmax()), softmax=float(p.max()))


def main():
    parser = argparse.ArgumentParser(description="PT11BM · lokale Einzelabfrage")
    parser.add_argument("model")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("slots")
    commands.add_parser("route", help="Nur Vorschlag zur Prüfung").add_argument("text")
    calc = commands.add_parser("calculate")
    calc.add_argument("slot", type=int)
    calc.add_argument("a", type=float)
    calc.add_argument("b", type=float)
    for name in _SENSORS:
        commands.add_parser(name, help="Ein JSON-Vektor über die Standardeingabe")
    args = parser.parse_args()
    try:
        model = Pocket.load(args.model)
        if args.command == "slots":
            result = model.slots()
        elif args.command == "route":
            result = model.route(args.text)
        elif args.command == "calculate":
            result = model.calculate(args.slot, args.a, args.b)
        else:
            raw = sys.stdin.buffer.read(65537)
            if len(raw) > 65536:
                raise ValueError("Eingabe zu groß")
            vector = json.loads(raw)
            if not isinstance(vector, list) or not all(type(v) in (float, int) for v in vector):
                raise ValueError("Zahlenliste erforderlich")
            result = model.sense(args.command, vector)
    except (ValueError, OSError, ArithmeticError, RecursionError):
        parser.error("Modell oder Eingabe ungültig. Format und Wertebereich prüfen.")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
