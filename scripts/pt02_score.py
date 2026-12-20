"""PT02 evaluation outside model processes. Pair and control scores stay separate."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from pt02_data import check, encode, load
from pt02_preflight import ARMS, messages

PARENT = "d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2"


def tally(questions, targets, answers, state):
    check(len(questions) == len(targets) == len(answers) == 13, "full family")
    pairs, controls, details = defaultdict(list), {}, {}
    for q in questions:
        k = q["key"]
        a = answers[k]
        goal = targets[k]["initial" if state == "blind" else state]
        if state == "blind" and q["pair"]:
            goal = "Unknown"
        ok = a["terminated"] is True and a["text"].strip().casefold() == goal.casefold()
        details[k] = dict(expected=goal, actual=a["text"], terminated=a["terminated"], ok=ok)
        if q["pair"]:
            pairs[q["pair"]].append(ok)
        else:
            controls[k] = ok
    check(len(pairs) == 4 and len(controls) == 5 and all(len(v)==2 for v in pairs.values()), "membership")
    return dict(pairs=sum(all(p) for p in pairs.values()), singles=sum(sum(p) for p in pairs.values()),
                controls=sum(controls.values()), details=details)


def evaluate(folder, root, family):
    raw = (folder/"report.json").read_bytes()
    cold = json.loads((folder/"cold.json").read_bytes())
    r = json.loads(raw)
    check(cold == dict(status="COLD_EXACT", report_sha256=sha256(raw).hexdigest(),
                       native_calls=r["native_calls"]), "replay receipt")
    check(r["contract"] == "pt02-preflight-v1" and r["family"] == family and
          r["source"]["state_sha256"] == PARENT and not r["admission"] and
          r["training_steps"] == 0, "fixed parent")
    qs = load(root, family+"-preflight-questions")
    goals = load(root, family+"-preflight-targets")
    book = load(root, family+"-rules")
    first = book["worlds"][0]
    initial = {**book["rules"], book["foreign"]:None}
    check(r["states"] == dict(initial=initial, corrected={**initial,first:book["correction"]},
                              withdrawn={**initial,first:None}), "journal state")
    seen, scores = {}, {}
    check(len(r["rows"]) == len(ARMS)*13, "fixed rows")
    for arm in ARMS:
        rows = [x for x in r["rows"] if x["arm"] == arm]
        for x, q in zip(rows, qs, strict=True):
            check(x["key"] == q["key"] and x["messages"] == messages(q,arm,book,r["states"]), "inputs")
            check(seen.setdefault(encode(x["messages"]),x["answer"]) == x["answer"], "inconsistent output")
        state = arm if arm in ("blind", "corrected", "withdrawn") else "initial"
        scores[arm] = tally(qs, goals, {x["key"]:x["answer"] for x in rows}, state)
    check(len(seen) == r["native_calls"], "generation count")
    failed = [a for a,v in scores.items() if v["controls"] != 5 or (a != "dialogue" and v["pairs"] != 4)]
    return dict(family=family, scores=scores, failed=failed, passed=not failed, admission=False)


if __name__ == "__main__":
    family, folder, data = sys.argv[1:]
    record = evaluate(Path(folder), Path(data), family)
    (Path(folder)/"evaluation.json").write_bytes(encode(record))
    print("PASS_FAMILY" if record["passed"] else "STOP_PREFLIGHT", record["failed"])
