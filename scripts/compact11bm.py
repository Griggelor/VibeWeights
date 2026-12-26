"""Build from two frozen states, then score in a separate process."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from vibeweights.child11ba import Child
from vibeweights.compact11bm import MAGIC, Compact, _scale
from vibeweights.compiler11bb import decision, point, verify_child


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/pt11"
BA = EVIDENCE / "assimilation11ba"
BB = EVIDENCE / "compiler11bb"
SOURCE = ROOT / "src/vibeweights/compact11bm.py"
BA_HASH = "9b035169e96a8b6bba981fe9b298c2c7f6d7a9ee2004064ce5a73e14460695c5"
BB_HASH = "1a242fbe849179f945c1697fcdaafa618a35f15ffe98e59f70a91958fa98e065"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def scale_code(x):
    digits, exponent = format(x, ".8e").split("e")
    code = (int(exponent) + 4)*900_000_000 + int(digits.replace(".", "")) - 100_000_000
    if not 0 <= code < 3_600_000_000 or _scale(code) != x:
        raise ValueError("lossy scale")
    return code


def compress(payload):
    return MAGIC + lzma.compress(payload, preset=6)


def build(ba, bb):
    ba = ba.replace(b"\r\n", b"\n")
    bb = bb.replace(b"\r\n", b"\n")
    if digest(ba) != BA_HASH or digest(bb) != BB_HASH:
        raise ValueError("unexpected BA/BB donor")
    child = Child(json.loads(ba))
    lesson = verify_child(json.loads(bb), child, ba)
    if any(v["type"] != "osc" for v in child.skills.values()):
        raise ValueError("unexpected head")
    meta = dict(names=child.names, threshold=lesson["threshold"], conventions=lesson["conventions"],
                osc={k: v["weights"] for k, v in child.skills.items()}, series=lesson["additional"])
    keys = sorted(child.lexicon)
    names = b"\n" + "\0".join(keys).encode() + b"\n"
    scales, rows = zip(*(child.lexicon[k] for k in keys), strict=True)
    packed = [struct.pack(f"<{len(child.names)}b", *r) for r in rows]
    dense = encode(meta) + names + struct.pack(f"<{len(keys)}d", *scales) + b"".join(packed)
    dense_decimal = encode(meta) + names + struct.pack(f"<{len(keys)}I", *map(scale_code, scales)) + b"".join(packed)
    directions = dict.fromkeys(packed)
    index = {x: i for i, x in enumerate(directions)}
    shared = struct.pack(f"<{len(keys)}H", *(index[r] for r in packed)) + b"".join(directions)
    candidates = {}
    for mode in ("direct", "shared"):
        table = scales if mode == "direct" else sorted(set(scales))
        values = struct.pack(f"<{len(table)}I", *map(scale_code, table))
        if len(table) != len(scales):
            lookup = {x: i for i, x in enumerate(table)}
            values += struct.pack(f"<{len(keys)}H", *(lookup[x] for x in scales))
        payload = encode(dict(meta, scale_count=len(table))) + names + values + shared
        candidates[mode] = compress(payload)
    # Select on serialized bytes before XZ so codec versions cannot change the weights.
    winner = "direct" if 4*len(scales) <= 4*len(set(scales)) + 2*len(scales) else "shared"
    model = candidates[winner]
    relevant = {k: lesson[k] for k in ("threshold", "conventions", "additional")}
    sizes = dict(ba=len(ba), bb=len(bb), subset=len(ba)+len(encode(relevant)),
                 dense_xz=len(compress(dense)), dense_decimal_xz=len(compress(dense_decimal)), model=len(model),
                 modes={k: len(v) for k, v in candidates.items()}, mode=winner,
                 features=len(keys), directions=len(index), width=len(child.names))
    return model, sizes


def isolated(blob, texts, points, work):
    with tempfile.TemporaryDirectory(dir=work) as folder:
        root = Path(folder)
        shutil.copyfile(SOURCE, root / "worker.py")
        (root / "model.vwb").write_bytes(blob)
        if sorted(p.name for p in root.iterdir()) != ["model.vwb", "worker.py"]:
            raise ValueError("unexpected file")
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-X", "utf8", "worker.py"],
            cwd=root, env={}, input=encode(dict(texts=texts, points=points)),
            capture_output=True, timeout=60, check=False,
        )
        if result.returncode:
            raise RuntimeError(result.stderr[:500])
        return json.loads(result.stdout)


def read(path):
    return json.loads(path.read_bytes())


def cohorts():
    az = EVIDENCE / "weights11az"
    questions = read(az / "questions.json")
    exam = read(BA / "exam.json")
    follow = read(BA / "followup.json")
    prior = read(BA / "followup-results.json")
    bb = read(BB / "language.json")
    blind = ROOT / "tests/routes11bm.json"
    if digest(blind.read_bytes().replace(b"\r\n", b"\n")) != (
        "41084d5d9f3f662bd9f23e35e9b689098e6ecbe1419da8b7ecb1d562a30f5161"
    ):
        raise ValueError("unexpected challenge")
    new = read(blind)
    old = sum((questions[k] for k in ("a", "b", "motion", "fresh")), [])
    old += list(read(az / "english.json").values()) + exam["old"]
    groups = {
        "legacy": (old, None),
        "quantum": (sum(exam["quantum"], []), [i for i in range(38, 50) for _ in range(4)]),
        "followup": (follow["old"] + follow["quantum"], prior["gold"]),
        "bb": (bb["exam"] + bb["reject"], list(range(38, 50))*2 + [-1]*len(bb["reject"])),
        "blind": ([x["text"] for x in new], [x["slot"] for x in new]),
    }
    return groups, prior["runs"][0]["predictions"]["restart"]


def score(routes, control, labels):
    result = {}
    for key, keep in (("general", lambda y: 0 <= y < 38), ("quantum", lambda y: y >= 38),
                      ("reject", lambda y: y == -1)):
        rows = [(a, i, j, y) for (a, i, _), j, y in zip(routes, control, labels, strict=True) if keep(y)]
        if not rows:
            continue
        result[key] = dict(
            n=len(rows), forced=sum(i == y for a, i, j, y in rows),
            rotated=sum(j == y for a, i, j, y in rows),
            correct=sum(a == "answer" and i == y for a, i, j, y in rows),
            wrong=sum(a == "answer" and i != y for a, i, j, y in rows),
            ask=sum(a == "ask" for a, i, j, y in rows), open=sum(a == "open" for a, i, j, y in rows),
        )
    return result


def evaluate(blob, sizes, work):
    import numpy as np
    from quantum11ba import matrices
    model = Compact.from_bytes(blob)
    reference = Child.load(BA / "protected.json")
    lesson = read(BB / "extension.json")
    if set(reference.lexicon) != set(model._links) or list(model.names) != reference.names:
        raise ValueError("routing vocabulary")
    for key, (scale, row) in reference.lexicon.items():
        gain, index = model._links[key]
        if scale != gain or row != list(model._rows[index]):
            raise ValueError("weight mismatch")
    broken = Child.load(BA / "protected.json")
    broken.lexicon = {k: (s, r[1:] + r[:1]) for k, (s, r) in broken.lexicon.items()}
    groups, expected = cohorts()
    texts = [t for batch, _ in groups.values() for t in batch]
    grid = np.linspace(-1, 1, 9)
    points = np.vstack([np.random.default_rng(116211).uniform(-1, 1, (1024, 2)),
                        np.stack(np.meshgrid(grid, grid), -1).reshape(-1, 2)])
    response = isolated(blob, texts, points.tolist(), work)
    routes = response["routes"]
    original = [list(decision(reference, t, lesson["threshold"])) for t in texts]
    if routes != original or len(expected) != 378 or [r[1] for r in routes[:378]] != expected:
        raise ValueError("decision mismatch")
    scores = {}
    start = 0
    for name, (batch, labels) in groups.items():
        end = start + len(batch)
        if labels is not None:
            scores[name] = score(routes[start:end], [broken.choose(t) for t in batch], labels)
        start = end
    truth = matrices(points)
    errors = {}
    for j in range(38, 50):
        predicted = response["values"][str(j)]
        if predicted != [point(lesson, j, *p, reference) for p in points.tolist()]:
            raise ValueError("numeric mismatch")
        error = np.asarray(predicted) - truth[:, j-38]
        errors[j] = dict(rmse=float(np.sqrt(np.mean(error**2))), peak=float(np.max(abs(error))))
    control = scores["quantum"]["quantum"]
    passed = (sizes["model"] < min(.4*(sizes["ba"] + sizes["bb"]), sizes["dense_xz"])
              and 2*sizes["directions"] <= sizes["features"]
              and 2*control["rotated"] <= control["forced"] and control["forced"] > 0
              and all(v["rmse"] < .03 for v in errors.values()))
    return dict(passed=passed, model_sha256=digest(blob), sizes=sizes, restart=len(routes),
                historical=len(expected), scores=scores, points=len(points), errors=errors)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "tmp/bm")
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    blob, sizes = build((BA / "protected.json").read_bytes(), (BB / "extension.json").read_bytes())
    Compact.from_bytes(blob)
    path = args.out / "model.vwb"
    path.write_bytes(blob)
    if args.evaluate:
        report = evaluate(path.read_bytes(), sizes, args.out)
        (args.out / "results.json").write_bytes(encode(report) + b"\n")
        print(json.dumps(report, indent=2))
        if not report["passed"]:
            raise SystemExit(1)
    else:
        print(json.dumps(sizes))


if __name__ == "__main__":
    main()
