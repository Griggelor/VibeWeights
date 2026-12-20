"""Recheck the raw PT02 preflight, lifecycle, replay hashes and all verdicts without ML dependencies."""
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from pt02_data import build, manifest, MANIFEST, check, encode, FAMILIES
from pt02_score import evaluate
from pt02_preflight import ARMS

DIRECTORY = Path(__file__).resolve().parents[1]/"docs/evidence/pt02"
COLUMNS = ["foreign", "hidden", "unruled", "capital", "sum"]


def read(directory, name):
    return json.loads((directory / (name+".json")).read_bytes())


def audit(directory, sets, f):
    raw = read(directory, "report")
    source = raw["source"]
    check(source["repo"] == "microsoft/Phi-4-mini-instruct" and
          source["revision"] == "cfbefacb99257ffa30c83adab238a50856ac3083", "checkpoint")
    evaluation = evaluate(directory, sets, f)
    check(encode(evaluation) == (directory/"evaluation.json").read_bytes(), "evaluation mismatch")
    rows = raw["rows"]
    check(len(rows) == len({(r["arm"],r["key"]) for r in rows}) == 78, "unique cases")
    for row in rows:
        a = row["answer"]
        check(0 < len(a["tokens"]) <= 24 and 0 < a["prefix_tokens"] <= 384 and
              a["terminated"] == (a["tokens"][-1] in source["eos"]) and
              not set(a["tokens"][:-1]).intersection(source["eos"]), "native termination")
    answers = {arm:{r["key"]: r["answer"] for r in rows if r["arm"]==arm} for arm in ARMS}
    check(answers["explicit"] == answers["journal"], "current journal")
    first, second = FAMILIES[f][0]
    qs = read(sets, f+"-preflight-questions")
    pairs = sorted(set(q["pair"] for q in qs if q["pair"]))
    for p in pairs:
        k1, k2 = p+"-"+first, p+"-"+second
        check(answers["blind"][k1]==answers["withdrawn"][k1], "reverted prompt")
        check(answers["journal"][k2]==answers["corrected"][k2]==answers["withdrawn"][k2], "untouched world")
    print(f, "native calls per process",raw["native_calls"], "order", first,second, pairs, COLUMNS)
    for arm, s in evaluation["scores"].items():
        def show(key):
            row = s["details"][key]
            return repr(row["actual"]) + ("" if row["ok"] else "!" + row["expected"])
        print(arm, s["pairs"],s["singles"],s["controls"],
              [(show(p+"-"+first),show(p+"-"+second)) for p in pairs], [show(c) for c in COLUMNS])
    return source, evaluation["failed"]


def verify(home=DIRECTORY):
    material = build()
    check(manifest(material)==json.loads(MANIFEST.read_bytes()), "pinned materials")
    failed = {}
    with TemporaryDirectory() as tmp:
        sets = Path(tmp)
        for key, data in material.items():
            (sets/(key+".json")).write_bytes(encode(data))
        source = None
        for f in FAMILIES:
            current, failed[f] = audit(home/("pt02_preflight-"+f),sets,f)
            check(source is None or current==source,"parent differs between families")
            source=current
    print("Preflight",failed)
    return not any(failed.values())


if __name__=="__main__":
    print("PASS_PREFLIGHT" if verify() else "STOP_PREFLIGHT")
