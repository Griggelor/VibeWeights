"""Descriptive block shift after PT11BT. Never updates a learned threshold."""
import argparse
import json
from pathlib import Path

import numpy as np

from routing11bt import SEEDS, lab, rt


def blocks(x, old, seed):
    rng = np.random.default_rng(seed)
    target = int(rng.permutation(sorted(set(range(6))-set(old)))[2])
    reserve = rng.permutation(lab.samples(x, old, 30, 40)[0])[:250]
    audio = lab.samples(x, [target], 0, 20)[0]
    gate = lab.boundary(audio, reserve[:200])
    gate[-1] -= lab.reserve_threshold(audio, reserve)
    index = np.arange(200).reshape(10, 20).T.ravel()
    params = {}
    for mode in ("full", "diagonal"):
        payload = rt.fit(mode, audio[index[:160]], audio[index[160:]], gate)
        params[mode] = (np.frombuffer(payload[:-4], "<f2").astype(float),
                        float(np.frombuffer(payload[-4:], "<f4")[0]))
    result = {}
    for lo, hi in ((16, 20), (20, 30), (30, 40), (40, 50)):
        test = lab.samples(x, [target], lo, hi)[0]
        active = rt._margin(test, gate) > 0
        block = dict(bo=int(active.sum()), total=len(active))
        for mode, (weights, limit) in params.items():
            distance = rt._distance(test[:, -60:], weights)
            block[mode] = int((active & (distance <= limit)).sum())
        result[str(lo)] = block
    return dict(seed=seed, target=target, blocks=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--source", type=Path, default=Path("tmp/bt/routing.json"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bt/blocks.json"))
    args = parser.parse_args()
    x, _ = lab.bn.material(args.data)
    expected = json.loads(args.source.read_text())
    rows = [blocks(x, old, base+i) for base in SEEDS for i, old in enumerate(lab.SPLITS)]
    for r in rows:
        first, second = r["blocks"]["30"], r["blocks"]["40"]
        for arm in ("bo", "full", "diagonal"):
            reference = [s["arms"][arm]["counts"]["third"]["active"] for s in expected["rows"]
                         if s["seed"] == r["seed"]]
            if reference != [first[arm]+second[arm]]*2:
                raise AssertionError("different primary activation counts")
    with args.out.open("x") as f:
        json.dump(dict(exploratory=True, rows=rows), f, separators=(",", ":"), allow_nan=False)
        f.write("\n")
