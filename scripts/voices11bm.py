"""Leave-one-speaker-out experiment. True labels stay in setup and scoring."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace

import numpy as np

from crossmodal11bm import restart, score
from vibeweights import crossmodal11bm as cm
from vibeweights.campus11au import Learner
from vibeweights.pocket11bm import Pocket
from vibeweights.sensor11bm import assimilate, unpack
from vibeweights.voices11bm import select


def material(root):
    with np.load(root/"speech.npz", allow_pickle=False) as data:
        x, y = data["x"], data["y"]
        keys = [k.split("_") for k in data["keys"]]
    speakers = sorted({name for _, name, _ in keys})
    if (len(speakers) != 6 or x.shape != (3000, 480) or y.shape != (3000,) or
            not np.isfinite(x).all() or len({a.tobytes() for a in x}) != 3000):
        raise ValueError("six complete distinct speech sets required")
    triples = [(speakers.index(name), int(digit), int(n)) for digit, name, n in keys]
    if (sorted(triples) != list(np.ndindex(6, 10, 50)) or
            not np.array_equal([t[1] for t in triples], y)):
        raise ValueError("unexpected recording identity")
    # Canonical ordering makes file enumeration irrelevant.
    ids = sorted(range(3000), key=triples.__getitem__)
    with np.load(root/"digits.npz", allow_pickle=False) as data:
        images, labels = data["trainx"], data["trainy"]
    if (images.shape != (60000, 14, 14) or images.dtype != np.uint8 or
            labels.shape != (60000,) or not np.array_equal(np.unique(labels), np.arange(10))):
        raise ValueError("unexpected image set")
    return x[ids].reshape(6,10,50,480), [images[labels == k].reshape(-1,196) for k in range(10)]


def split(x, voice):
    other = np.delete(x, voice, axis=0)
    def rows(group, start, stop):
        part = group[:, :, start:stop]
        y = np.broadcast_to(np.arange(10)[None,:,None], part.shape[:3])
        return part.reshape(-1,480), y.ravel()
    new = x[voice:voice+1]
    return (rows(other, 0, 35), rows(other, 35, 40)[0], rows(other, 40, 50),
            rows(new, 0, 30), rows(new, 30, 50))


def train(x, y, seed, rng):
    teacher = Learner(480, 10, seed, 80)
    for _ in range(20):
        order = rng.permutation(len(x))
        for start in range(0, len(x), 64):
            idx = order[start:start+64]
            teacher.learn(x[idx], y[idx])
    if teacher.t != 560:
        raise RuntimeError("unexpected training budget")
    return assimilate(teacher.w)


def pair(audio, labels, bank, rng):
    pixels = np.stack([rng.choice(group, 30, replace=False) for group in bank])
    if len({r.tobytes() for r in pixels.reshape(-1,196)}) != 300:
        raise ValueError("duplicated picture")
    # Independently permute within both subsets, preserving all train/check boundaries.
    parts = []
    for lo, hi in ((0,20), (20,30)):
        idx = rng.permutation(np.arange(300).reshape(10,30)[:,lo:hi].ravel())
        y = labels[idx]
        j = idx % 30
        correct = pixels[y,j]
        swap = np.where((y == 2) | (y == 3), 5-y, y)
        if int(np.sum(swap != y)) != 2*(hi-lo):
            raise RuntimeError("incorrect partial swap")
        views = dict(paired=correct, shuffle=correct[rng.permutation(len(y))],
                     shift=pixels[(y+1)%10,j], swap=pixels[swap,j])
        for name, view in views.items():
            if {r.tobytes() for r in correct} != {r.tobytes() for r in view}:
                raise RuntimeError("unmatched image budget")
            if name == "swap" and not np.array_equal(np.any(view != correct, axis=1), swap != y):
                raise RuntimeError("selective intervention drift")
        parts.append((audio[idx], y, views))
    a, b = parts
    return (np.vstack([a[0], b[0]]), np.r_[a[1],b[1]],
            {k:np.vstack([a[2][k], b[2][k]])/255. for k in a[2]})


def run(voice, x, bank, digits):
    seed = voice + 1
    training, reserve, old, target, new = split(x, voice)
    train_rng, pair_rng = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(2))
    blob = train(*training, seed, train_rng)
    ear = unpack(blob)
    original = cm.encode(ear)
    pocket = SimpleNamespace(_sensors={"digits":digits, "speech":ear})
    audio, labels, images = pair(*target, bank, pair_rng)
    models = dict(base=(ear, {}), audio=cm.audio_only(ear,audio),
                  direct=cm.instructed(ear,audio,labels))
    for mode, view in images.items():
        full, info = cm.adapt(pocket, audio, view)
        models[mode] = full, info
        models[mode+"_half"] = cm.damped(ear, full), info
        models[mode+"_select"] = select(pocket, audio[:200], view[:200], reserve,
                                         audio[200:], view[200:])
        if mode == "paired":
            small, small_info = cm.adapt(pocket, audio[:200], view[:200])
            models["half200"] = cm.damped(ear, small), small_info
            models["full200"] = small, small_info
            models["audio200"] = cm.audio_only(ear,audio[:200])
    if original != cm.encode(ear):
        raise RuntimeError("mutated donor")
    models["rollback"] = cm.decode(original), {}
    # No final example or label reaches any training or selection call.
    test = np.vstack([new[0], old[0]])
    gold = np.r_[new[1], old[1]]
    before = ear.scores(test).argmax(1) == gold
    results = {}
    for key, (model, info) in models.items():
        record = cm.encode(model)
        p = restart(record, test)
        if not np.array_equal(p, model.scores(test)):
            raise RuntimeError("restart drift")
        row = dict(info=info, sha256=hashlib.sha256(record).hexdigest(),
                   new=score(p[:200], gold[:200], before[:200]),
                   old=score(p[200:], gold[200:], before[200:]))
        subgroup = np.isin(gold[:200], [2,3])
        row["two_three"] = score(p[:200][subgroup], gold[:200][subgroup], before[:200][subgroup])
        results[key] = row
    if results["base"] != results["rollback"]:
        raise RuntimeError("rollback drift")
    return dict(seed=seed, source_sha256=hashlib.sha256(blob).hexdigest(), results=results)


def summarize(rows):
    runs = [r["results"] for r in rows]
    totals = {}
    for k in runs[0]:
        totals[k] = {}
        for group in ("new","old","two_three"):
            totals[k][group] = {field:sum(r[k][group][field] for r in runs)
                                for field in ("correct","lost","gained","confident_errors")}
    def success(k):
        gains = [r[k]["new"]["correct"]-r["base"]["new"]["correct"] for r in runs]
        return (sum(v >= 4 for v in gains) >= 4 and min(gains) >= 0
                and all(r[k]["old"]["lost"] <= 4 for r in runs))
    guard = all(r[k]["info"]["blocked"] and r[k+"_select"]["info"]["quarters"] == 0
                and r[k+"_select"]["info"]["train"]["blocked"]
                and all(r[key]["sha256"] == r["base"]["sha256"] for key in (k,k+"_half",k+"_select"))
                for r in runs for k in ("shuffle","shift"))
    selected = totals["paired_select"]
    return dict(half_passed=success("paired_half"),
                selection_passed=(success("paired_select")
                    and selected["old"]["lost"] < totals["paired"]["old"]["lost"]
                    and selected["new"]["correct"] > totals["audio"]["new"]["correct"]),
                rejected_all=guard, totals=totals)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bm/voices.json"))
    args = parser.parse_args()
    start = time.perf_counter()
    x, bank = material(args.data)
    digits = Pocket.load(args.model)._sensors["digits"]
    rows = []
    for voice in range(6):
        row = run(voice, x, bank, digits)
        rows.append(row)
        print(voice+1, {k:(r["new"]["correct"],r["old"]["lost"],r["info"].get("quarters"))
              for k,r in row["results"].items() if k in
              ("base","paired","paired_half","paired_select","half200","swap","swap_select")}, flush=True)
    report = summarize(rows)
    report.update(runs=rows, seconds=time.perf_counter()-start,
                  restarts=sum(len(row["results"]) for row in rows),
                  files={f:hashlib.sha256((args.data/f).read_bytes()).hexdigest()
                         for f in ("digits.npz","speech.npz")})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(report, f, allow_nan=False, indent=2)
        f.write("\n")
    print({k:v for k,v in report.items() if k not in ("runs","totals")})


if __name__ == "__main__":
    main()
