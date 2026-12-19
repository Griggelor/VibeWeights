"""Orchestrate one fixed PT01 trial. Evaluation labels stay outside the native worker."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from pt01_evaluation import baseline, comparison, score
from pt01_inputs import WORLDS, read_file, MANIFEST

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("result")
COHORT = Path("cohort")


def dump(file, value):
    (OUT / file).write_text(json.dumps(value, sort_keys=True, indent=2)+"\n", encoding="utf-8")


def worker(*args):
    subprocess.run([sys.executable, str(ROOT / "scripts" / "pt01_native.py"), *args], check=True)


def evaluate(folder, split, originals):
    for suffix in ("questions", "controls"):
        name = f"{split}-{suffix}.json"
        shutil.copyfile(folder/name, COHORT/name)
    for arm in ("parent", "child", "replay"):
        worker(arm, "--split", split)
    parent, child = [json.loads((OUT/f"{split}-{arm}.json").read_bytes()) for arm in ("parent","child")]
    results = {}
    for family in WORLDS:
        a, b = [r["rows"][family] for r in (parent, child)]
        if split == "development":
            original = [dict(key=x["key"], prompt=x["prompt"], answer=x["answer"])
                        for x in originals[family]["rows"] if x["arm"] == "blind"]
            if a != original:
                raise ValueError("parent drift")
        if [x["prompt"] for x in a] != [x["prompt"] for x in b]:
            raise ValueError("context mismatch")
        start, end = [score(rows, folder, split, family) for rows in (a, b)]
        results[family] = dict(parent=start, child=end, gate=comparison(start, end))
    dump(split+"-evaluation.json", results)
    for p in COHORT.iterdir():
        p.unlink()
    return all(r["gate"]["passed"] for r in results.values())


def run(folder):
    subprocess.run([sys.executable, str(ROOT/"scripts/prepare_transfer_01.py"), str(folder)], check=True)
    for name in json.loads(MANIFEST.read_bytes()):
        read_file(folder, name)
    originals = {}
    for family in WORLDS:
        data = ROOT / "docs" / "evidence" / "pt01" / family
        raw = (data/"report.json").read_bytes()
        cold = json.loads((data/"cold.json").read_bytes())
        if cold["status"] != "COLD_EXACT" or sha256(raw).hexdigest() != cold["report_sha256"]:
            raise ValueError("parent evidence")
        originals[family] = json.loads(raw)
    checks = {f: baseline(r, folder) for f, r in originals.items()}
    dump("source-check.json", checks)
    if not all(r["gate"]["passed"] for r in checks.values()):
        return "STOP_BASELINE"
    worker("download")
    for suffix in ("questions", "labels"):
        name = "practice-"+suffix+".json"
        shutil.copyfile(folder/name, COHORT/name)
    worker("train")
    for p in COHORT.iterdir():
        p.unlink()
    if not (OUT/"child.safetensors").exists():
        return "STOP_NUMERICAL_PROBE"
    for split in ("development", "calibration", "final"):
        if not evaluate(folder, split, originals):
            return "STOP_"+split.upper()
    return "ALL_BOUNDED_CHECKS_PASSED"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=False)
    COHORT.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        result = run(Path(tmp)/"inputs")
    dump("decision.json", dict(status=result, admission=False))
    print(result)
