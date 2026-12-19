"""Offline cross-check of the original synthetic ZIPs. No model or GitHub token needed."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

PARENT = "d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load(root, name, contract, calls):
    prefix = "result/" if name == "journal-readout-01" else ""
    with ZipFile(root / (name + ".zip")) as z:
        data = z.read(prefix + "report.json")
        cold = json.loads(z.read(prefix + "cold.json"))
    digest = hashlib.sha256(data).hexdigest()
    r = json.loads(data)
    check(r["contract"] == contract and r["training_steps"] == 0 and
          r["admission"] is False and cold["admission"] is False and
          r["source"]["state_sha256"] == PARENT, "identity " + name)
    check(cold["status"] == "COLD_EXACT" and cold["report_sha256"] == digest
          and cold["native_outputs_regenerated"] is True
          and r["native_calls"] == cold["native_calls"] == calls, "cold " + name)
    print(name, digest)
    return r


def velocity(root):
    from lab04_scope import experiment, WORLDS
    for world in WORLDS:
        old = load(root, "lab03-" + world, "lab03-transfer-v1", 12)
        failed = {(x["case"], x["arm"]): x for x in old["rows"] if not x["answer"]["terminated"]}
        check(old["world"] == world and len(failed) == 5, "old world")
        for part, n in (("extend", 5), ("fresh", 6)):
            r = load(root, f"lab04-{part}-{world}", "lab04-scope-v1", n)
            check(r["world"] == world and r["part"] == part, "part")
            rows = r["rows"]
            answers = {x["prompt"]: x["answer"] for x in rows}
            check(len(answers) == n and rows == experiment(world, part, answers.__getitem__)["rows"],
                  "fresh scoring")
            for x in rows:
                a = x["answer"]
                if part == "extend":
                    y = failed.pop((x["case"], x["arm"]))
                    b = y["answer"]
                    check(x["prompt"] == y["prompt"] and x["target"] == y["target"] and
                          a["prefix_sha256"] == b["prefix_sha256"] and len(b["tokens"]) == 96
                          and a["tokens"][:96] == b["tokens"], "old token prefix")
                print(x["case"], x["arm"], x["target"], x["outcome"], x["strict"],
                      len(a["tokens"]), repr(a["text"][-100:]))
            if part == "fresh":
                for i in (0, 3):
                    a, b = rows[i:i+2]
                    p, q = a["prompt"], b["prompt"]
                    check(len(p) == len(q) and sum(x != y for x, y in zip(p, q)) == 1, "room pair")
                    print("pair", world, a["case"], a["strict"] and b["strict"])
        check(not failed, "coverage")


def journal(root):
    with ZipFile(root / "journal-readout-01.zip") as z:
        host = json.loads(z.read("host.json"))
    check(host["passed"] == host["total"] == len(host["cases"]) == 11 and
          all(x["expected"] == x["actual"] and x["pass"] for x in host["cases"]), "host")
    rows = load(root, "journal-readout-01", "journal-readout-01", 16)["rows"]
    check(len(rows) == 16, "journal rows")
    targets = ("boat", "train", "tea", None, "bicycle", None, "tea", None)
    for i, value in enumerate(targets):
        blind, assisted = rows[i*2:i*2+2]
        check(blind["arm"] == "blind" and assisted["arm"] == "readout", "arms")
        check(blind["prompt"] == rows[(i % 4)*2]["prompt"], "blind invariant")
        for x, target in ((blind, "Unknown"), (assisted, value or "Unknown")):
            a = x["answer"]
            check(x["journal_value"] == value and x["target"] == target and
                  x["correct"] == (a["terminated"] and a["text"].strip().casefold() == target.casefold()),
                  "journal score")
            print(x["stage"], x["arm"], x["world"], x["relation"], target, x["correct"], repr(a["text"]))


def episode(root):
    r = load(root, "episode-03", "de-episode-03", 6)
    check(len(r["proposals"]) == len(r["calls"]) == 6 and len(r["checks"]) == 11, "episode size")
    for p, c in zip(r["proposals"], r["calls"]):
        check(p["match"] == (p["target"] == p["actual"] and c["answer"]["terminated"]), "proposal")
        check((p["decision"] == "Ja") == (p["match"] and p["requested"]), "approval")
        print(p)
    print(r["checks"], r["recalled"])


def scope(root):
    for family, first, second in (("badge", "gold", "silver"), ("parcel", "east", "west")):
        r = load(root, "scope_readout_02-" + family, "scope-readout-02", 22)
        check(r["family"] == family and len(r["rows"]) == 27 and
              len({x["prompt"] for x in r["rows"]}) == 22, "scope rows")
        goals = [first, second, second, first, "Unknown", "Unknown", "Unknown", "5", "Paris"]
        for arm in ("blind", "mixed", "scoped"):
            rows = [x for x in r["rows"] if x["arm"] == arm]
            check([x["target"] for x in rows] == goals, "crossed labels")
            for x in rows:
                a = x["answer"]
                check(x["strict"] == (a["terminated"] and a["text"].strip().casefold() ==
                                      x["target"].casefold()), "scope score")
                if arm == "blind" or x["world"] is None:
                    check(not x["evidence"], "no evidence")
                elif arm == "scoped":
                    check(len(x["evidence"]) == int(x["world"] != "jade") and
                          all(v.startswith("In " + x["world"] + ",") for v in x["evidence"]), "scope")
                else:
                    check(len(x["evidence"]) == 2, "mixed")
            check(r["totals"][arm] == [sum(x["strict"] for x in block)
                                        for block in (rows[:4], rows[4:])], "totals")
            print(arm, r["totals"][arm], [x["answer"]["text"] for x in rows])


def intervention(root):
    for world, goals in (("positive", ("11", "5")), ("negative", ("5", "11"))):
        r = load(root, "room_intervention_05-" + world, "room-intervention-05", 10)
        check(r["world"] == world and len(r["rows"]) == 10, "world")
        for i, goal in enumerate(goals):
            rows = r["rows"][5*i:5*i+5]
            room = "EF"[i]
            check([x["mode"] for x in rows] == ["matching", "foreign", "first", "last", "empty"]
                  and [x["target"] for x in rows] == [goal, "Unknown", goal, goal, "Unknown"],
                  "intervention conditions")
            base = rows[-1]["prompt"]
            for x in rows:
                a = x["answer"]
                lines = a["text"].strip().splitlines()
                markers = [line for line in lines if line.lstrip().casefold().startswith("final:")]
                strict = (a["terminated"] and len(lines) > 1 and len(markers) == 1
                          and lines[-1] == "Final: " + x["target"])
                check(x["strict"] == strict and x["room"] == room, "intervention score")
                reduced = x["prompt"]
                for shown in x["displayed"]:
                    end = 8 if goals["EF".index(shown)] == "11" else 4
                    reduced = reduced.replace(f"In room {shown} a copper cart starts at velocity 6. "
                                              f"After 2 ticks its velocity is {end}. ", "")
                check(reduced == base, "matched evidence")
                print(world, room, x["mode"], x["target"], x["value"], strict,
                      len(a["tokens"]), repr(a["text"][-70:]))


def arithmetic(root):
    from anchor_control_03 import experiment
    r = load(root, "anchor-control-03", "anchor-control-03", 12)
    answers = {x["prompt"]: x["answer"] for x in r["rows"]}
    check(len(answers) == 12 and experiment(answers.__getitem__)["rows"] == r["rows"],
          "arithmetic scores")
    for family in ("badge", "parcel"):
        old = load(root, "scope_readout_02-" + family, "scope-readout-02", 22)
        for x in old["rows"]:
            if x["case"] == "anchor-sum":
                check(answers[x["prompt"]] == x["answer"], "anchor replay")
    for x in r["rows"]:
        print(x["case"], x["arm"], x["target"], repr(x["answer"]["text"]), x["strict"])


if __name__ == "__main__":
    checks = {f.__name__: f for f in (velocity, journal, episode, scope, intervention, arithmetic)}
    for key in sys.argv[2:] or checks:
        checks[key](Path(sys.argv[1]))
