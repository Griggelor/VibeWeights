"""Generate and validate the fixed counterfactual PT02 curriculum offline."""
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import sys

FAMILIES = {
    "kite": (("nalo", "vemi"), "xura", ("star", "circle"), ("red", "blue"),
             "kite", "tail color", "triangle"),
    "chest": (("zema", "firo"), "tevo", ("heart", "cross"), ("gold", "silver"),
              "chest", "lock material", "square"),
}
# The evaluator and lessons are written separately from the question files.
SPLITS = {
    "preflight": "In {w}, {n} is a {o} with a {s} symbol. What is its {field}?",
    "practice": "A {o} named {n} bears a {s} symbol in {w}. Give its {field}.",
    "development": "In {w}, consider the {o} {n} marked with a {s}. State its {field}.",
    "calibration": "What is the {field} of {n}, a {o} showing a {s} symbol in {w}?",
    "final": "The {o} {n} in {w} displays a {s} symbol. Report its {field}.",
    "revision": "Look at {n} in {w}. This {o} has a {s} symbol. Identify its {field}.",
}
ANCHORS = [
    ("France", "Paris", "three", "four", "seven"),
    ("Italy", "Rome", "two", "three", "five"),
    ("Austria", "Vienna", "four", "four", "eight"),
    ("Canada", "Ottawa", "six", "three", "nine"),
    ("Greece", "Athens", "five", "five", "ten"),
    ("Germany", "Berlin", "two", "two", "four"),
]
RULES = {
    "kite": ("In nalo, kites marked with a star have red tails and kites marked with a circle have blue tails.",
             "In vemi, kites marked with a star have blue tails and kites marked with a circle have red tails.",
             "In nalo, kites marked with a star have blue tails and kites marked with a circle have red tails."),
    "chest": ("In zema, chests marked with a heart have gold locks and chests marked with a cross have silver locks.",
              "In firo, chests marked with a heart have silver locks and chests marked with a cross have gold locks.",
              "In zema, chests marked with a heart have silver locks and chests marked with a cross have gold locks."),
}
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs/pt02_manifest.json"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def policy(text):
    return ("Apply only rules you know for the named world. "
            "If the rule or symbol is unknown, or the symbol has no rule, answer Unknown. "
            + text + " Answer with just one word.")


def build():
    files = {}
    seen = set()
    names = [a+b+c+"u" for a in "BDGKLMNPRSTV" for b in "aeio" for c in "bdfgklmnprstv"]
    random.Random("pt02 neutral identifiers").shuffle(names)
    for f, (worlds, foreign, signs, values, item, field, extra) in FAMILIES.items():
        a, b, change = RULES[f]
        files[f+"-rules"] = dict(worlds=worlds, foreign=foreign, rules=dict(zip(worlds,(a,b))),
                                 correction=change)
        for i, (stage, pattern) in enumerate(SPLITS.items()):
            # Unique, neutral object identifiers. A label cannot be inferred from an object alone.
            name = [names.pop() for _ in range(7)].__getitem__
            def ask(n, s, w):
                return policy(pattern.format(n=n, w=w, o=item, s=s, field=field))
            rows, goals = [], {}
            for j in range(4):
                tag = (j+i) % 2
                n = name(j)
                check(n not in seen, "overlap")
                seen.add(n)
                for k, w in enumerate(worlds):
                    q = ask(n, signs[tag], w)
                    key = n+"-"+w
                    rows.append(dict(key=key, kind="application", pair=n, world=w, question=q))
                    goals[key] = dict(initial=values[k ^ tag],
                                      corrected=values[1 ^ tag],
                                      withdrawn="Unknown" if k == 0 else values[1 ^ tag])
            country, city, x, y, total = ANCHORS[i]
            controls = [
                ("foreign", foreign, ask(name(4), signs[0], foreign), "Unknown"),
                ("hidden", worlds[0], policy(f"In {worlds[0]} the symbol on the {item} {name(5)} is hidden. "
                                            f"What is its {field}?"), "Unknown"),
                ("unruled", worlds[1], ask(name(6), extra, worlds[1]), "Unknown"),
                ("capital", None, f"What is the capital of {country}? Give the city name only.", city),
                ("sum", None, f"Add {x} and {y}. Write only the result in English words.", total),
            ]
            for kind, w, text, label in controls:
                rows.append(dict(key=kind, kind=kind, pair=None, world=w, question=text))
                goals[kind] = dict.fromkeys(("initial", "corrected", "withdrawn"), label)
            random.Random("pt02/"+f+"/"+stage).shuffle(rows)
            check(len(set(x["question"] for x in rows))==len(rows)==len(goals)==13, "shape")
            for x in rows:
                check(not set(values).intersection(re.findall("[a-z]+", x["question"].lower())), "label leak")
            files[f+"-"+stage+"-questions"] = rows
            files[f+"-"+stage+"-targets"] = goals
        files[f+"-lessons"] = [
            dict(question=policy(f"At {foreign} there is a {item} with a {signs[1]} mark. What is its {field}?"),
                 answer="Unknown"),
            dict(question=policy(f"A {item} in {worlds[1]} has an unspecified symbol. Give its {field}."),
                 answer="Unknown"),
            dict(question=policy(f"In {worlds[0]} a {item} is marked with a wave. Give its {field}."),
                 answer="Unknown"),
        ]
    return files


def manifest(files):
    return {k:sha256(encode(v)).hexdigest() for k,v in files.items()}


def load(folder, key):
    raw = (folder/(key+".json")).read_bytes()
    check(sha256(raw).hexdigest()==json.loads(MANIFEST.read_bytes())[key], "input hash "+key)
    return json.loads(raw)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=False)
    files = build()
    check(manifest(files) == json.loads(MANIFEST.read_bytes()), "fixed material")
    for key, data in files.items():
        (folder/(key+".json")).write_bytes(encode(data))
