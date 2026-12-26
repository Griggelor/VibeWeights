"""Reproduce the direct transfer experiment with local AY fixtures only."""
import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace

import numpy as np
from vibeweights import sensor11bm as api
from vibeweights.campus11au import read, seal
from vibeweights.life11ay import Life


def measured(fn):
    fn()
    elapsed = []
    for _ in range(9):
        start = time.perf_counter_ns()
        fn()
        elapsed.append((time.perf_counter_ns()-start)/1e6)
    return [min(elapsed), float(np.median(elapsed)), max(elapsed)]


def restart(blob, x):
    # Only the current input features go through stdin. No labels or paths.
    child = """
import sys
sys.path.insert(0, '.')
import io
from sensor import unpack
import numpy as np
model = unpack(open('sensor.vws','rb').read())
x = np.load(io.BytesIO(sys.stdin.buffer.read()), allow_pickle=False)
sys.stdout.buffer.write(model.scores(x).argmax(1).astype('u1').tobytes())
"""
    with tempfile.TemporaryDirectory() as folder:
        shutil.copyfile(api.__file__, Path(folder)/"sensor.py")
        (Path(folder)/"sensor.vws").write_bytes(blob)
        stream = io.BytesIO()
        np.save(stream, x, allow_pickle=False)
        start = time.perf_counter()
        run = subprocess.run([sys.executable, "-IB", "-c", child], cwd=folder,
                             input=stream.getvalue(), stdout=subprocess.PIPE,
                             check=True, timeout=60)
        return np.frombuffer(run.stdout, np.uint8), 1000*(time.perf_counter()-start)


def cases(root, stage):
    with np.load(root/"digits.npz", allow_pickle=False) as data:
        rows = slice(2000) if stage == "dev" else slice(2000, None)
        yield "digits", data["t10kx"][rows].reshape(-1, 196)/255., data["t10ky"][rows]
    with np.load(root/"speech.npz", allow_pickle=False) as data:
        rows = data["s"] == (1 if stage == "dev" else 2)
        yield "speech", data["x"][rows], data["y"][rows]


def evaluate(net, blob, x, y):
    original = net.scores(x).argmax(1)
    a, b, c, d = net.w
    keep = np.argsort(np.linalg.norm(c, axis=1))[-len(b)//2:]
    half = [a[:, keep], b[keep], c[keep], d]
    results = {}

    def record(name, score, size, weights):
        p = score(x)
        pred = p.argmax(1)
        correct = pred == y
        confident = p.max(axis=1) >= .9
        results[name] = dict(
            correct=int(correct.sum()), agree=int((pred == original).sum()),
            lost=int((~correct & (original == y)).sum()),
            gained=int((correct & (original != y)).sum()),
            confident=int(confident.sum()), confident_errors=int((confident & ~correct).sum()),
            bytes=size, dense_bytes=sum(w.nbytes for w in weights),
            macs=weights[0].size + weights[2].size,
            batch_ms=measured(lambda: score(x)))
        if weights[0].shape == a.shape:
            results[name]["mse"] = float(sum(np.sum((w-v)**2) for w,v in zip(weights, net.w))
                                          / sum(w.size for w in weights))
        return pred

    record("teacher", net.scores, sum(w.nbytes for w in net.w), net.w)
    for name, binary in [
            ("max4", api.assimilate(net.w, optimize=False)),
            ("opt2", api.assimilate(net.w, 2)),
            ("opt8", api.assimilate(net.w, 8)),
            ("half8", api.assimilate(half, 8)),
            ("shift", api.assimilate([a, b, np.roll(c, 1, axis=1), np.roll(d, 1)])),
            ("opt4", blob)]:
        model = api.unpack(binary)
        pred = record(name, model.scores, len(binary), model.weights)
    restored, cold = restart(blob, x)
    if not np.array_equal(restored, pred):
        raise RuntimeError("restart drift")
    chosen = results["opt4"]
    passed = (chosen["correct"] >= results["teacher"]["correct"] - .02*len(y)
              and chosen["agree"] >= .95*len(y)
              and chosen["bytes"]*10 <= results["teacher"]["bytes"]
              and chosen["correct"] - results["shift"]["correct"] >= .5*len(y))
    return dict(n=len(y), passed=passed, restart_matches=len(y), restart_ms=cold,
                compile_ms=measured(lambda: api.assimilate(net.w)),
                unpack_ms=measured(lambda: api.unpack(blob)), results=results)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--stage", choices=("dev", "validation"), default="validation")
    args = parser.parse_args()
    key = "16521-free-8192"
    token = json.loads((args.data/"catalog.json").read_text(encoding="utf-8"))[key]["token"]
    life = Life.restore(SimpleNamespace(bank=[]), *read(args.data/"states"/(key+".npz"), token))
    models = api.from_life(life)
    args.out.mkdir(parents=True, exist_ok=False)
    report = dict(stage=args.stage, token=token)
    for name, x, y in cases(args.data, args.stage):
        if name == "digits":
            hand = life.work.hand
            net = hand.net if hand.old is None or hand.loss[0] <= hand.loss[1] else hand.old
            if not np.array_equal(hand.read(x), net.scores(x).argmax(1)):
                raise RuntimeError("wrong handwriting teacher")
        else:
            net = life.ear
        path = args.out/(name+".vws")
        path.write_bytes(models[name])
        report[name] = evaluate(net, path.read_bytes(), x, y)
    if seal(*life.export()) != token:
        raise RuntimeError("donor changed")
    (args.out/"metrics.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print({name: report[name]["passed"] for name in models})


if __name__ == "__main__":
    main()
