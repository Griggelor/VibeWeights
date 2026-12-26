"""Export only the frozen AY sensors and BA/BB heads. No personal state."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import numpy as np

from compact11bm import BA, BB, build
from vibeweights import pocket11bm
from vibeweights.campus11au import read, seal
from vibeweights.life11ay import Life
from vibeweights.sensor11bm import from_life


AY_FILE = "6e7b2dea42d88ed10c32af19c6023c465f9edf8bdb469e12c9026cee97a13e7b"
AY_TOKEN = "9eb62076e6e38ccb33887dea26d745eb81d47ed5acb82ac57473d3ba32814df6"
RUNTIME = ("compact11bm.py", "sensor11bm.py", "pocket11bm.py")


def export(data):
    with (data/"states/16521-free-8192.npz").open("rb") as f:
        raw = f.read((4 << 20) + 1)
    if sha256(raw).hexdigest() != AY_FILE:
        raise ValueError("Originalstand AY 16521 erforderlich")
    life = Life.restore(SimpleNamespace(bank=[]), *read(io.BytesIO(raw), AY_TOKEN))
    sensors = from_life(life)
    if seal(*life.export()) != AY_TOKEN:
        raise RuntimeError("AY state changed")
    compact, _ = build((BA/"protected.json").read_bytes(), (BB/"extension.json").read_bytes())
    return pocket11bm.pack(sensors["digits"], sensors["speech"], compact)


def verify(folder, data):
    def run(*args, vector=None, reject=False):
        result = subprocess.run(
            [sys.executable, "-E", "-s", "-B", "-X", "utf8", "pocket11bm.py", "model.vwp", *args],
            cwd=folder, input=json.dumps(vector).encode(), capture_output=True, timeout=30)
        if reject:
            if result.returncode != 2 or result.stdout:
                raise RuntimeError("invalid input accepted")
            return
        if result.returncode:
            raise RuntimeError("portable CLI failed")
        return json.loads(result.stdout)

    if set(p.name for p in folder.iterdir()) != {*RUNTIME, "model.vwp"}:
        raise RuntimeError("unexpected runtime files")
    slots = run("slots")
    route = run("route", "Welche Chance hat der Zustand Null bei einer Z-Messung?")
    calc = run("calculate", "40", "0", "0")
    if ([s["slot"] for s in slots] != list(range(38, 50)) or route["slot"] != 40
            or route["action"] != "review" or "estimate" in route or abs(calc["estimate"] - 1) > .001):
        raise RuntimeError("route or estimate mismatch")
    run("calculate", "37", "0", "0", reject=True)
    run("calculate", "40", "nan", "0", reject=True)
    run("digits", vector=[0.]*195, reject=True)
    result = dict(physics_slots=len(slots), route=route, calculate=calc, rejected=3)
    if data is not None:
        for name in ("digits", "speech"):
            with np.load(data/(name+".npz"), allow_pickle=False) as d:
                if name == "digits":
                    x, y = d["t10kx"][2000].reshape(-1)/255., d["t10ky"][2000]
                else:
                    idx = np.flatnonzero(d["s"] == 2)[0]
                    x, y = d["x"][idx], d["y"][idx]
            pred = run(name, vector=x.tolist())
            if pred["digit"] != y:
                raise RuntimeError("sensor mismatch")
            result[name] = dict(correct=True, count=1)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bm/pocket"))
    parser.add_argument("--examples", action="store_true", help="Zwei lokale AY-Testfälle prüfen")
    args = parser.parse_args()
    blob = export(args.data)
    src = Path(pocket11bm.__file__).parent
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for file in RUNTIME:
            shutil.copyfile(src/file, folder/file)
        (folder/"model.vwp").write_bytes(blob)
        summary = verify(folder, args.data if args.examples else None)
        summary.update(model_bytes=len(blob), sha256=sha256(blob).hexdigest(),
                       runtime_bytes=sum((folder/f).stat().st_size for f in RUNTIME))
        (folder/"summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
        shutil.copytree(folder, args.out)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
