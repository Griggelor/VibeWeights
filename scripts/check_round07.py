"""Replay the frozen comparison scores without torch, a model or network access."""
from collections import Counter
import json
from math import exp, isclose, isfinite, log1p
from pathlib import Path
from statistics import mean
import subprocess
import sys
import tempfile

from dialogue07 import cases
from pt01_diagnose import design, granite_design, LABELS, check, digest, PREV, ROOT, ARCHIVE
from pt01_inputs import read_file
from pt01_evaluation import score, comparison

EVIDENCE = ARCHIVE/"round07"
GROUPS = ("practice", "name", "template", "development", "control", "anchor")


def read(path):
    return json.loads(path.read_bytes())


def load(name):
    folder = EVIDENCE/name
    r = read(folder/"report.json")
    c = read(folder/"cold.json")
    check(c["status"] == "COLD_EXACT" and c["report_sha256"] == digest(folder/"report.json")
          and c["native_calls"] == r["native_calls"] and r["training_steps"] == 0
          and not r["admission"], name)
    return r


def correct(row, expected):
    a = row["answer"]
    return a["terminated"] and a["text"].strip().casefold() == expected.casefold()


def decompose(rows):
    """Partition target surprisal into exact pair mass and class choice given that pair."""
    move, choose, tokens = 0., 0., 0
    for row in rows:
        target = row["target"]
        a = row["options"][target]
        b, = (row["options"][w] for w in LABELS[row["family"]] if w != target)
        check(a["ids"][0] != b["ids"][0], "overlapping event")
        x, y = a["total"], b["total"]
        pair = max(x,y) + log1p(exp(-abs(x-y)))
        move -= pair
        choose += pair-x
        tokens += len(a["ids"])
    return dict(pair=move/tokens, within=choose/tokens, tokens=tokens)


def matched(rows, inputs):
    check(len(rows) == len(inputs), "row count")
    cache = {}
    for row, original in zip(rows, inputs, strict=True):
        check(all(row[k] == v for k, v in original.items()), "question drift")
        a = row["answer"]
        check(a["tokens"] and cache.setdefault(row["prompt"], a) == a, "generation drift")
    return cache


def phi(folder, arm):
    r = load("pt01-diagnose-"+arm)
    prior = read(PREV/("development-"+arm+".json"))
    check(r["state"] == prior["model_state"] and r["source"] == read(PREV/"training.json")["source"]
          and r["arm"] == arm, "model state")
    cache = matched(r["rows"], design(folder))
    check(len(cache) == r["native_calls"] == 40, "native calls")
    for rows in prior["rows"].values():
        for x in rows:
            check(cache[x["prompt"]] == x["answer"], "PT01 answer drift")
    labels = read_file(folder, "practice-labels.json")
    targets = read_file(folder, "development-labels.json")
    controls = read_file(folder, "development-control-labels.json")
    stage = {}
    for g in GROUPS:
        rows = [x for x in r["rows"] if x["group"] == g]
        for x in rows:
            if "dev" in x:
                check(labels[x["key"]] == targets[x["dev"]], "label pairing")
            x["target"] = labels.get(x["key"], controls.get(x["key"]))
            if g == "anchor":
                continue
            opts = x["options"]
            for val in opts.values():
                lp = val["logp"]
                check(len(lp) == len(val["ids"]) and val["ids"][-1] == r["source"]["eos"][0]
                      and all(isfinite(a) and a <= 0 for a in lp)
                      and isclose(sum(lp), val["total"]) and val["rank"] >= 1, "token scores")
                for i, t in enumerate(x["top5"]):
                    if t["token"] == val["ids"][0]:
                        check(isclose(t["logp"], lp[0]) and val["rank"] <= i+1, "first token")
            if g != "control":
                y = x["target"]
                alt, = (w for w in LABELS[x["family"]] if w != y)
                x["margin"] = opts[y]["total"] - opts[alt]["total"]
                x["first_margin"] = opts[y]["logp"][0] - opts[alt]["logp"][0]
                x["case_margin"] = (sum(exp(opts[w]["total"]) for w in (y, y.capitalize()))
                                    - sum(exp(opts[w]["total"]) for w in (alt, alt.capitalize())))
        a = dict(n=len(rows), free=sum(correct(x, x["target"]) for x in rows),
                 outputs=dict(Counter(x["answer"]["text"] for x in rows)))
        if g != "anchor":
            a["unknown_first"] = mean(exp(x["options"]["Unknown"]["logp"][0]) for x in rows)
            a["unknown_full"] = mean(exp(x["options"]["Unknown"]["total"]) for x in rows)
        if g not in ("control", "anchor"):
            a.update({key: sum(x[key] > 0 for x in rows) for key in ("margin","first_margin","case_margin")})
            a["avg_margin"] = mean(x["margin"] for x in rows)
            a["avg_rank"] = mean(x["options"][x["target"]]["rank"] for x in rows)
            t = [x["options"][x["target"]] for x in rows]
            a["ce"] = -sum(v["total"] for v in t)/sum(len(v["ids"]) for v in t)
            parts = decompose(rows)
            check(isclose(a["ce"], parts["pair"]+parts["within"]), "CE decomposition")
            a.update(parts)
        stage[g] = a
        print(arm, g, a)
    if arm == "child":
        geom = r["geometry"]
        check(geom["indices"] == [i for i, x in enumerate(r["rows"]) if x["group"] != "anchor"]
              and all(isfinite(v) and v > 0 for v in geom["norms"]), "geometry")
        vectors = [r["rows"][i] for i in geom["indices"]]
        for family in LABELS:
            for other in ("control", "different family"):
                vals = [geom["cosine"][i][j] for i,a in enumerate(vectors)
                        for j,b in enumerate(vectors) if a["group"] == "practice" and a["family"] == family
                        and ((b["group"] == "control" and b["family"] == family) if other == "control"
                             else (b["group"] == "practice" and b["family"] != family))]
                print("practice vs", family, other, len(vals), mean(vals))
            for g in ("practice", "development"):
                vals = [geom["cosine"][i][j] for i, a in enumerate(vectors)
                        for j, b in enumerate(vectors) if i < j and a["family"] == b["family"] == family
                        and a["group"] == b["group"] == g and a["target"] != b["target"]]
                check(len(vals) == 4, "opposite classes")
                print("opposite classes", g, family, min(vals), mean(vals), max(vals))
    return r["rows"], stage


def pt01(folder, model):
    if model == "phi":
        rows = []
        for f in LABELS:
            for x in read(ARCHIVE/"pt01"/f/"report.json")["rows"]:
                rows.append(dict(x, family=f, group=x["arm"]))
    elif model == "granite":
        r = load("pt01-diagnose-granite")
        check(r["arm"] == model and r["state"] == r["source"]["state_sha256"], "Granite state")
        rows = r["rows"]
    else:
        r = load("dialogue07-qwen")
        rows = r["pt01"]
    check(len(matched(rows, granite_design())) == 56, "PT01 distinct")
    result = {}
    for family in LABELS:
        scores = {}
        for arm in ("blind", "scoped", "both", "reverse"):
            arm_rows = [x for x in rows if x["family"] == family and x["group"] == arm]
            scores[arm] = score(arm_rows, folder, "development", family)
            if arm == "scoped":
                relaxed = [dict(x, answer=dict(x["answer"], text=x["answer"]["text"].strip().removesuffix(".")))
                           for x in arm_rows]
                print(model, family, "scoped, diagnostic single terminal period stripped",
                      score(relaxed, folder, "development", family)["applications"])
        gate = comparison(scores["blind"], scores["scoped"])
        result[family] = dict(scores=scores, gate=gate)
        print(model, family, {k: (v["applications"], v["controls"]) for k,v in scores.items()}, gate)
    return result


def paired_context(folder):
    """Same question, only supplied rule order changes. Count distinct hits and failures."""
    truth = read_file(folder, "development-labels.json")
    truth.update(read_file(folder, "development-control-labels.json"))
    refs = {model: {} for model in ("phi", "granite", "qwen")}
    for model, records in refs.items():
        if model == "phi":
            rows = [dict(x, group=x["arm"]) for f in LABELS
                    for x in read(ARCHIVE/"pt01"/f/"report.json")["rows"]]
        else:
            rows = (load("pt01-diagnose-granite")["rows"] if model == "granite"
                    else load("dialogue07-qwen")["pt01"])
        for r in rows:
            records[r["group"], r["key"]] = correct(r, truth[r["key"]])
    for model in ("granite", "qwen"):
        for group in ("scoped", "both", "reverse"):
            for kind, labels in (("application", [k for k in truth if "-" not in k]),
                                 ("unknown", [k for k, v in truth.items() if v == "Unknown"])):
                pairs = [(refs["phi"][group,k], refs[model][group,k]) for k in labels]
                print(model, group, kind, "versus Phi, gains and losses",
                      pairs.count((False, True)), pairs.count((True, False)))


def dialogue(model):
    r = load("dialogue07-"+model)
    check(r["model"] == model and r["native_calls"] == (74 if model == "qwen" else 18), "S0 arms")
    if model != "qwen":
        old = load("pt01-diagnose-"+("parent" if model == "phi" else model))
        check(r["source"] == old["source"], "model changed across tasks")
    rows = r["dialogue"]
    for row, q in zip(rows, cases(), strict=True):
        check(all(row[k] == v for k, v in q.items()), "dialogue drift")
    return rows


def review():
    marks = read(EVIDENCE/"review.json")
    scores = {}
    blind = {}
    for model in ("phi", "granite", "qwen"):
        rows = dialogue(model)
        print(model, "input/output tokens", sum(r["answer"]["prefix_tokens"] for r in rows),
              sum(len(r["answer"]["tokens"]) for r in rows))
        scores[model] = {}
        for r in rows:
            key = r["scene"]+"/"+r["kind"]
            a = r["answer"]
            entry = marks[model][key]
            check(entry["text"] == a["text"] and type(entry["correct"]) is bool and
                  (a["terminated"] or not entry["correct"]), "review binding")
            item = (key, a["terminated"], entry)
            check(blind.setdefault(entry["blind_id"], item) == item, "shared verdict")
            scores[model][key] = entry["correct"]
        check(set(scores[model]) == set(marks[model]), "review coverage")
        print(model, "dialogue", sum(scores[model].values()),
              "wrong", [k for k, v in scores[model].items() if not v])
    check(set(blind) == set(range(1,52)), "blind ids")
    print("Review disagreement", sorted(i for i, (_, _, e) in blind.items()
                                        if e["first_correct"] != e["second_correct"]))
    print("Oracle upper bound", sum(any(s[k] for s in scores.values()) for k in scores["phi"]))
    for m in ("granite", "qwen"):
        wins = [k for k, v in scores[m].items() if v and not scores["phi"][k]]
        losses = [k for k, v in scores[m].items() if not v and scores["phi"][k]]
        print(m, "unique gains vs Phi", wins, "losses", losses)
    return scores


def main():
    manifest = read(EVIDENCE/"manifest.json")
    actual = {f.relative_to(EVIDENCE).as_posix():digest(f) for f in EVIDENCE.rglob("*.json")
              if f.name != "manifest.json"}
    check(actual == manifest["sha256"], "archive integrity")
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)/"sets"
        subprocess.run([sys.executable, str(ROOT/"scripts/prepare_transfer_01.py"), str(folder)],
                       check=True)
        for arm in ("parent", "child"):
            phi(folder, arm)
        results = {m: pt01(folder, m) for m in ("phi", "granite", "qwen")}
        paired_context(folder)
        scores = review()
        for model in ("granite", "qwen"):
            v = scores[model]
            core = ("empty","near","withdrawal","correction","retention")
            passed = (all(f["gate"]["passed"] for f in results[model].values())
                      and all(x for k, x in v.items() if k.split("/")[1] in core)
                      and all(sum(x for k, x in v.items() if k.startswith(scene+"/")) >= 8
                              for scene in ("atelier","radio")))
            print(model, "PT01 and S0 numerical prerequisites", passed,
                  "(distinct benefit is reviewed separately)")


if __name__ == "__main__":
    main()
