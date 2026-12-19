"""Audit downloaded Actions artifacts. Run with the ZIP directory as argument."""
import json
import sys
import hashlib
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(directory, name, size, contract, calls=None):
    with ZipFile(directory / (name + ".zip")) as z:
        data = z.read("report.json")
        cold = json.loads(z.read("cold.json"))
    report = json.loads(data)
    digest = hashlib.sha256(data).hexdigest()
    check(cold["status"] == "COLD_EXACT" and cold["report_sha256"] == digest
          and cold["native_outputs_regenerated"] is True, name + " cold")
    check(report["contract"] == contract and report["training_steps"] == 0
          and report["admission"] is False and cold["admission"] is False
          and len(report["rows"]) == size and report["native_calls"] == cold["native_calls"] == (calls or size),
          name + " experiment")
    check(report["source"]["state_sha256"] ==
          "d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2", "parent")
    if not name.startswith("dialogue-de"):
        check(report["world"] == name.split("-")[-1], name + " world")
    print(name, digest)
    return report["rows"]


def lab02(directory):
    for world in ("positive", "negative"):
        rows = read(directory, "lab02-" + world, 27, "lab02-number-preference-v1")
        long = read(directory, "continuation-" + world, 6, "lab02-continuation-v1")
        pairs = {(r["level"], r["arm"]): r for r in rows}
        check(len(pairs) == 27, "duplicate rows")
        for arm in ("original", "rename", "integer"):
            print(arm, Counter(r["outcome"] for r in rows if r["arm"] == arm))
        for level, arm in pairs:
            if arm != "original" or level == "missing":
                continue
            a, b = pairs[level, arm], pairs[level, "integer"]
            check(a["target"] == b["target"] and
                  a["prompt"].rsplit("\n", 1)[0] == b["prompt"].rsplit("\n", 1)[0], "pair")
            x, y = [r["scores"]["values"][r["target"]] for r in (a, b)]
            print(level, x["rank"], y["rank"],
                  [round(y[k] - x[k], 3) for k in ("first", "eos", "total")],
                  a["answer"]["text"][:12], b["answer"]["text"][:12])
        for r in long:
            old = pairs[r["level"], r["arm"]]
            a, b = old["answer"], r["answer"]
            check(old["prompt"] == r["prompt"] and old["target"] == r["target"]
                  and a["prefix_sha256"] == b["prefix_sha256"]
                  and b["tokens"][:len(a["tokens"])] == a["tokens"], "continuation")
            print(r["level"], r["arm"], b["terminated"], repr(b["text"][-85:]))


def lab03(directory):
    from lab03_transfer import experiment, CONTRACT, WORLDS
    for world in WORLDS:
        rows = read(directory, "lab03-" + world, 12, CONTRACT)
        answers = {r["prompt"]: r["answer"] for r in rows}
        check(len(answers) == 12 and experiment(world, answers.__getitem__)["rows"] == rows,
              "reconstructed cases and scores")
        for r in rows:
            strict = r["outcome"] == "correct" and r["format_ok"]
            print(world, r["case"], r["arm"], r["target"], r["value"], r["outcome"],
                  strict, repr(r["answer"]["text"][-100:]))


def controls(directory):
    rows = read(directory, "dialogue-de-v2", 12, "de-proposals-v2", 9)
    check(sum(r["answer"] is not None for r in rows) == 9, "actual calls")
    prior = read(directory, "dialogue-de", 8, "de-proposals-v1")
    for a, b in zip(prior, rows):
        check(a["text"] == b["text"] and a["target"] == b["target"], "paired statements")
        if b["answer"] is not None:
            check(a["prompt"] == b["prompt"] and a["answer"] == b["answer"], "unchanged model output")
    for r in rows:
        check(r["observed"] == r["target"] and not r["error"], "proposal boundary")
        if r["answer"] is not None:
            check(r["answer"]["terminated"], "completion")
        print(r["text"], r["observed"], r["outcome"], repr((r["answer"] or {}).get("text")))


def dialogue(directory):
    rows = read(directory, "dialogue-de", 8, "de-proposals-v1")
    for r in rows:
        print(r["text"], r["target"], r["observed"], r["outcome"], r["error"],
              repr(r["answer"]["text"][-180:]))


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    for key in sys.argv[2:] or ("lab02", "lab03", "dialogue"):
        {"lab02": lab02, "lab03": lab03, "dialogue": dialogue, "controls": controls}[key](directory)
