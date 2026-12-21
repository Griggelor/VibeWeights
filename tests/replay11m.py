"""Recompute both final neural decisions from serialized weights without learner imports.

Use after the main trial. The trial supplies the held-out texts and input basis.
This is a forward-pass audit, not a second training implementation.
"""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from audit11m import audit, require


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def stamp(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), sort_keys=True,
                                     allow_nan=False).encode()).hexdigest()


def parse(text):
    # Only the trial's unescaped vocabulary, deliberately independent of the runtime parser.
    domain, a, b, suffix = re.fullmatch(
        r'Im Bereich "(\w+)" hat A (\d+) und B (\d+)\. Was haben A und B nach diesen Schritten: (.+)\?',
        text).groups()
    steps = []
    for part in suffix.split(", "):
        verb, count = re.fullmatch(r'"(\w+)" (\d+)-mal', part).groups()
        steps.append((verb, int(count)))
    return domain, int(a), int(b), steps


def readout(state, raw):
    x = {k: v/(1+abs(v)) for k, v in raw.items()}
    hidden = []
    for index, cell in enumerate(state["units"]):
        parent = cell["parent"]
        require(-1 <= parent < index, "invalid recurrent lineage")
        z = cell["direction"]*x.get(cell["feature"], 0)
        hidden.append(math.tanh(z + (0 if parent == -1 else .7*hidden[parent])))
    method = state["methods"][state["selected"]]
    terms = [v*method["weights"].get(k, 0) for k, v in x.items()]
    terms.extend(w*hidden[int(i)] for i, w in method["unit_weights"].items())
    return 1/(1+math.exp(-max(-40, min(40, math.fsum([method["bias"], *terms])))))


def check(seed, arm, base, tasks, folder, report):
    log = read(folder/f"{seed}-{arm}.json")
    version, school, mode, source, episodes, history, state = log
    require(source == stamp(base) == state["base"] and mode == state["mode"] == arm and
            version == "pt11m-v1" and school == f"{version}/{seed}", "wrong journal")
    require(stamp([version, school, state, episodes, history]) == report["receipt"] and
            stamp(state) == history[-1]["state"], "bad final state")
    words, taught = {}, set()
    for (lesson, _), record, entry in zip(episodes, history, report["blocks"], strict=True):
        require(all(entry[k] == v for k, v in record.items()), "edited block evidence")
        for text in lesson["facts"]:
            verb = text.split('"')[3]
            a, b, n, c, d = map(int, re.findall(r'\d+', text))
            require(verb not in words and (c-a) % n == (d-b) % n == 0, "invalid fact")
            words[verb] = ((c-a)//n, (d-b)//n)
        for text, labels in [*lesson["offers"].values(), *lesson["rows"]]:
            domain, a, b, steps = parse(text)
            require(domain != "Energie", "held-out domain leaked")
            taught.add(frozenset(v for v, _ in steps))
            da = sum(words[v][0]*n for v, n in steps)
            db = sum(words[v][1]*n for v, n in steps)
            require(labels == [int(da == -db), int(a+da > b+db)], "bad teacher")
    result = Counter()
    require(len(tasks) == len(set(t[0][0] for t in tasks)) == 128, "exam coverage")
    for (text, labels), amounts in tasks:
        domain, a, b, steps = parse(text)
        require(domain == "Energie" and frozenset(v for v, _ in steps) not in taught,
                "exam pair leaked")
        da, db = (sum(words[v][j]*n for v, n in steps) for j in (0, 1))
        require(amounts == [a+da, b+db] and labels == [int(da+db == 0), int(a+da > b+db)],
                "incorrect exam label")
        x = {"balance": (a-b)/6, "domain:"+domain: 1.}
        for j, (v, n) in enumerate(steps):
            x["word:"+v] = n/3
            if arm != "blind":
                x[f"a:{j}"], x[f"b:{j}"] = (z*n/3 for z in words[v])
        if arm == "blind":
            da, db = 0, 0
        else:
            x.update(da=da/4, db=db/4)
        signal = [math.tanh(z) for z in ((a-b)/6, da/4, db/4)] + [1]
        for j, weights in enumerate(base["shared"]):
            x[f"core:{j}"] = math.tanh(math.fsum(w*z for w, z in zip(weights, signal, strict=True)))
        heads = state["heads"]
        peer = [2*readout(h, x)-1 for h in heads]
        pred = [int(readout(h, dict(x, peer=peer[1-i])) >= .5) for i, h in enumerate(heads)]
        result["joint"] += pred == labels
        for role, y, p in zip(("a", "b"), labels, pred, strict=True):
            result[role] += y == p
            result[f"{role}_{y}_as_{p}"] += 1
    require(all(report["exam"][k] == result[k] for k in ("a", "b", "joint")), "score mismatch")
    return result


def verify(report, folder):
    audit(report)
    counts = {}
    for row in report["rows"]:
        seed = row["seed"]
        base, tasks = read(folder/f"{seed}-exam.json")
        require(stamp(base) == row["base"], "wrong input weights")
        for name, record in row["arms"].items():
            counts.setdefault(name, Counter()).update(check(seed, name, base, tasks, folder, record))
    return counts


if __name__ == "__main__":
    print(json.dumps(verify(read(Path(sys.argv[1])), Path(sys.argv[2])), sort_keys=True))
