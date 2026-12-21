"""Reconstruct every PT11M Deep parent, including the less successful ones."""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import tempfile

from trial_development11m import freeze, materials, study, digest, require, encode

ROOT = Path(__file__).resolve().parents[1]
ANCESTRY = ROOT / "docs/evidence/pt11/depth11m.json"


def record(seed):
    rows = json.loads(ANCESTRY.read_text(encoding="utf-8"))["rows"]
    row = rows[seed-1641]
    require(row["seed"] == seed, "wrong historical start")
    return row["base"], row["arms"]["deep"]["receipt"]


def rebuild(seed):
    with tempfile.TemporaryDirectory() as root:
        base = freeze(Path(root), seed)[0]["spaced96"]
    course, _ = study(base, f"balanced/{seed}", "deep", materials(seed))
    require((digest(base), course.receipt) == record(seed), "unverified PT11M parent")
    return [base, course.save(), course.receipt]


def parent(seed, cache=None):
    from vibeweights.development11m import Course
    if cache is None:
        base, data, receipt = rebuild(seed)
    else:
        base, data, receipt = json.loads((cache/f"{seed}.json").read_text(encoding="utf-8"))
    require((digest(base), receipt) == record(seed), "changed parent")
    return base, Course.restore(base, f"balanced/{seed}", "deep", data, receipt)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i, payload in enumerate(pool.map(rebuild, range(1641, 1657)), 1641):
            (args.directory/f"{i}.json").write_text(encode(payload), encoding="utf-8")
