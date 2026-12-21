"""Recompute the bounded readiness decision, using files from one run."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from vibeweights.gate10 import FILES, decision


def run(folder):
    data, inputs = {}, {}
    for name in FILES:
        raw = (folder/(name+".json")).read_bytes().replace(b"\r\n", b"\n")
        data[name] = json.loads(raw)
        inputs[name] = sha256(raw).hexdigest()
    return dict(inputs=inputs, **decision(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path(__file__).resolve().parents[1]/"docs/evidence/pt10")
    args = parser.parse_args()
    print(json.dumps(run(args.results),sort_keys=True,separators=(",",":"),allow_nan=False))
