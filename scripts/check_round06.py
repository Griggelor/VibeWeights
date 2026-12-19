"""Reconstruct scores independently from archived synthetic answers in this round."""
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs" / "evidence" / "round06"
PARENT = "d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def report(name):
    folder = (ARCHIVE.parent / "pt01" / name.removeprefix("pt01_parent-")
              if name.startswith("pt01_parent-") else ARCHIVE / name)
    raw = (folder / "report.json").read_bytes()
    cold = json.loads((folder / "cold.json").read_bytes())
    r = json.loads(raw)
    check(cold["status"] == "COLD_EXACT" and cold["report_sha256"] == sha256(raw).hexdigest()
          and cold["native_outputs_regenerated"] and cold["native_calls"] == r["native_calls"],
          "cold reproduction")
    check(r["source"]["state_sha256"] == PARENT and r["training_steps"] == 0
          and not r["admission"], "frozen parent")
    print(name, r["native_calls"], sha256(raw).hexdigest())
    return r


def parent(root):
    labels = {}
    for kind in ("labels", "control-labels"):
        labels.update(json.loads((root / f"development-{kind}.json").read_bytes()))
    for family in ("fabric", "lamp"):
        r = report("pt01_parent-" + family)
        check(r["family"] == family and len(r["rows"]) == 36, "family")
        cache, scores = {}, {}
        for arm in ("blind", "scoped", "both", "reverse"):
            rows = [x for x in r["rows"] if x["arm"] == arm]
            check(len(rows) == 9, "arm")
            right = []
            for x in rows:
                a = x["answer"]
                check(cache.setdefault(x["prompt"], a) == a, "duplicate prompt drift")
                target = labels[x["key"]]
                ok = a["terminated"] and a["text"].strip().casefold() == target.casefold()
                right.append(ok)
                print(arm, x["key"], target, ok, repr(a["text"]))
            scores[arm] = [sum(right[:4]), sum(right[4:])]
        check(len(cache) == r["native_calls"], "generation count")
        print(family, scores)


def world():
    from world06 import experiment
    pooled = {}
    for side in ("positive", "negative"):
        r = report("world06-" + side)
        by_text = {x["prompt"]: x["answer"] for x in r["rows"]}
        check(len(by_text) == 10 and r["world"] == side and
              experiment(side, by_text.__getitem__)["rows"] == r["rows"], "world replay")
        for x in r["rows"]:
            value = (x["target"], x["answer"], x["strict"])
            check(pooled.setdefault(x["prompt"], value) == value, "shared question drift")
            print(x["id"], x["target"], x["value"], x["strict"], x["answer"]["terminated"])
        print(side, sum(x["strict"] for x in r["rows"]), "/", len(r["rows"]))
    print("Distinct prompts", sum(v[2] for v in pooled.values()), "/", len(pooled))


def specialists():
    from bilinear_trial import predict as bp, evaluate as be, CELLS, task
    from factor_capacity import experiment
    from check_factor_identifiability import results
    from text_factor_trial import predict as tp, run
    from text_factor_guard import audit
    a = ARCHIVE / "bilinear"
    b = ARCHIVE / "text"
    facts = json.loads((a/"report.json").read_bytes())
    raw = (a/"weights.json").read_bytes()
    check(sha256(raw).hexdigest() == facts["weight_sha256"], "bilinear parameter receipt")
    out = bp(json.loads(raw))
    check(out == facts["predictions"] and be(out) == facts["scores"], "factor reproduction")
    truth = task("exception")
    for seed, states in out.items():
        if seed.startswith("exception-"):
            changes = [(x == truth[cell], y == truth[cell])
                       for cell, x, y in zip(CELLS, states["learned"], states["shared"])
                       if cell[0] != 0 and x != y]
            print(seed, "shared losses, gains, still wrong",
                  changes.count((True, False)), changes.count((False, True)),
                  changes.count((False, False)))
    check(experiment() == json.loads((a/"capacity.json").read_bytes()), "capacity reproduction")
    check(results() == json.loads((a/"identifiability.json").read_bytes()), "completion sets")
    text = json.loads((b/"report.json").read_bytes())
    check(tp(**json.loads((b/"inference.json").read_bytes())) == text["outputs"], "text reproduction")
    check(audit(b) == json.loads((b/"guard.json").read_bytes()), "guard reproduction")
    with tempfile.TemporaryDirectory() as work:
        check(run(Path(work)/"text")["scores"] == text["scores"], "text scores")
    print("Both isolated specialists reproduced from weights.")


def joined():
    from text_factor_trial import predict, dataset, CLASSES
    folder = ARCHIVE / "journal-to-factor"
    cold = json.loads((folder/"cold-input.json").read_bytes())
    rec = json.loads((folder/"report.json").read_bytes())
    answers = predict(**cold)["11"]
    check(answers == rec["predictions"] and rec["cold_exact"], "journal to weights cold")
    check(answers["corrected"] == answers["without_propagation"], "unpropagated control")
    cases = [p for p in dataset()[1] if p["world"]]
    check([x["text"] for x in cases] == cold["questions"], "journal questions")
    for stage, values in answers.items():
        counts = dict(new=0, focus=0, other=0, abstain=values.count("Unknown"))
        for case, value in zip(cases, values, strict=True):
            focus = case["world"] == "Avero"
            target = case["target"]
            if focus and stage == "corrected":
                target = next(x for x in CLASSES if x != target)
            if focus and stage in ("withdrawn", "without_propagation"):
                target = "Unknown"
            if value == target:
                counts["focus" if focus else "other"] += 1
                counts["new"] += int(case["kind"] == "new")
        check(counts == rec["stages"][stage], "journal scores")
    print("Journal to weights", rec["stages"])


def native(root):
    from pt01_evaluation import score, comparison, baseline, inputs
    folder = ARCHIVE / "pt01-native"
    originals = {k: report("pt01_parent-"+k) for k in ("fabric", "lamp")}
    source = {k: baseline(v, root) for k, v in originals.items()}
    check(source == json.loads((folder/"source-check.json").read_bytes()) and
          all(v["gate"]["passed"] for v in source.values()), "native prerequisites")
    summary = json.loads((folder/"training.json").read_bytes())
    check(summary["parent"] == PARENT and not summary["admission"], "native identity")
    fit = summary["result"]
    check(fit["parent_state_sha256"] == PARENT == summary["source"]["state_sha256"]
          and fit["source_unchanged"] and not fit["admission"]
          and (fit["rank"], fit["basis"], fit["seed"], fit["lr"], fit["relative_cap"])
          == (4, "aligned", 524, 0.02, 0.03), "fit protocol")
    probe = fit["probe"]
    check(bool(probe["cases"]), "missing gradient probe")
    for row in probe["cases"]:
        passed = (row["finite"] and row["logits_exact"] and row["ce_exact"]
                  and row["relative_l2"] is not None and row["relative_l2"] <= .02
                  and row["cosine"] is not None and row["cosine"] >= .999)
        check(passed == row["passed"], "gradient threshold")
    check(probe["passed"] == all(row["passed"] for row in probe["cases"]), "probe receipt")
    if probe["passed"]:
        check(fit["status"] == "CONSTRUCTED" and fit["steps"] == len(fit["trajectory"]) == 16
              and fit["baseline_ce"] == fit["zero_ce"] and fit["merged_native_ce"] >= 0
              and 0 < fit["realized_relative_change"] <= .03 and "state_sha256" in fit,
              "candidate receipt")
    else:
        check(fit["status"] == "PROBE_REFUSED" and fit["steps"] == 0 and
              "state_sha256" not in fit, "probe refusal")
    print("Training", fit["status"], fit["steps"])
    decision = "ALL_BOUNDED_CHECKS_PASSED" if "state_sha256" in fit else "STOP_NUMERICAL_PROBE"
    for split in ("development", "calibration", "final"):
        path = folder / (split+"-evaluation.json")
        if decision.startswith("STOP"):
            check(not list(folder.glob(split+"-*.json")), "data after stop")
            continue
        stats = json.loads(path.read_bytes())
        raw = (folder/(split+"-child.json")).read_bytes()
        cold = json.loads((folder/(split+"-cold.json")).read_bytes())
        check(cold["status"] == "COLD_EXACT" and sha256(raw).hexdigest() == cold["report_sha256"],
              "native child replay")
        p = json.loads((folder/(split+"-parent.json")).read_bytes())
        c = json.loads(raw)
        check(p["model_state"] == PARENT and c["model_state"] == fit["state_sha256"] != PARENT, "child state")
        check(p["native_calls"] == c["native_calls"] == cold["native_calls"] == 16, "native calls")
        pairs = {}
        for family in ("fabric", "lamp"):
            for m in (p, c):
                check([(x["key"], x["prompt"]) for x in m["rows"][family]]
                      == list(inputs(root, family, split)), "question parity")
            if split == "development":
                blind = [{k: x[k] for k in ("prompt", "answer", "key")}
                         for x in originals[family]["rows"] if x["arm"] == "blind"]
                check(p["rows"][family] == blind, "parent drift")
            a, b = [score(m["rows"][family], root, split, family) for m in (p, c)]
            for x, y, old, new in zip(p["rows"][family], c["rows"][family],
                                      a["correct"], b["correct"], strict=True):
                item = (old, new, x["answer"], y["answer"])
                check(pairs.setdefault(x["prompt"], item) == item, "shared controls")
                print(x["key"], repr(x["answer"]["text"]), repr(y["answer"]["text"]), old, new)
            check(stats[family] == dict(parent=a, child=b, gate=comparison(a, b)), "score mismatch")
            if not comparison(a, b)["passed"]:
                decision = "STOP_" + split.upper()
            print(split, family, a, b, comparison(a, b))
        check(len(pairs) == 16, "distinct questions")
        print("Distinct prompts, parent, child, gains, losses", len(pairs),
              sum(a for a, b, *_ in pairs.values()), sum(b for a, b, *_ in pairs.values()),
              sum(b and not a for a, b, *_ in pairs.values()),
              sum(a and not b for a, b, *_ in pairs.values()))
    check(json.loads((folder/"decision.json").read_bytes()) == dict(status=decision, admission=False),
          "decision mismatch")
    print("Decision", decision)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        manifest = json.loads((ARCHIVE/"manifest.json").read_bytes())
        actual = {f.relative_to(ARCHIVE.parent).as_posix(): sha256(f.read_bytes()).hexdigest()
                  for directory in (ARCHIVE, ARCHIVE.parent/"pt01")
                  for f in directory.rglob("*.json") if f.name != "manifest.json"}
        check(actual == manifest["sha256"], "evidence files")
        print("Verified archive files", len(actual))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "data"
        subprocess.run([sys.executable, str(ROOT / "scripts" / "prepare_transfer_01.py"), str(path)],
                       check=True)
        for key in sys.argv[1:] or ("parent", "world", "specialists", "joined", "native"):
            if key == "parent":
                parent(path)
            elif key == "world":
                world()
            elif key == "specialists":
                specialists()
            elif key == "joined":
                joined()
            elif key == "native":
                native(path)
            else:
                raise ValueError(key)
