"""Independently reopen both scope runs and compare their raw answers with reported scores."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from hashlib import sha256
from pt02_data import ROOT, build, encode, check, FAMILIES
from scope_pt02 import prepare
from confirm_pt02 import evaluate
from check_pt02 import verify as first, read, COLUMNS
from inspect_pt02 import summarize

DIRECTORY=ROOT/"docs/evidence/pt02"
CELLS=((False,False),(False,True),(True,False),(True,True))


def review(directory,sets,originals,f):
    scores=evaluate(directory,sets,originals,f)
    check(encode(scores)==(directory/"evaluation.json").read_bytes(),"evaluation bytes")
    report=read(directory,"report")
    answers=defaultdict(dict)
    for x in report["rows"]:
        if "scope" not in x:
            answers[x["arm"]][x["key"]]=x["answer"]
    check(answers["journal"]==answers["explicit"],"journal equals reference")
    a,b=FAMILIES[f][0]
    pairs=sorted(k[:-(len(a)+1)] for k in answers["blind"] if k.endswith("-"+a))
    check(len(pairs)==4,"paired keys")
    for p in pairs:
        k1,k2=p+"-"+a,p+"-"+b
        check(answers["withdrawn"][k1]==answers["blind"][k1],"withdrawal first")
        check(answers["withdrawn"][k2]==answers["corrected"][k2]==answers["journal"][k2],
              "unchanged second")
    print(f,a,b,pairs,COLUMNS)
    for arm,s in scores["scores"].items():
        def answer(k):
            d=s["details"][k]
            return repr(d["actual"])+("" if d["ok"] else "!"+d["expected"])
        print(arm,s["pairs"],s["singles"],s["controls"],
              [(answer(p+"-"+a),answer(p+"-"+b)) for p in pairs],[answer(k) for k in COLUMNS])
    comparisons=defaultdict(dict)
    for row in scores["diagnostic"]:
        comparisons[row["arm"],row["key"]][row["scope"],row["format"]]=row["text"]
    check(len(comparisons)==4 and all(set(x)==set(CELLS) for x in comparisons.values()),"factorial layout")
    for key,x in comparisons.items():
        print(key,"original / format / scope / both",[x[k] for k in CELLS])
    controls=("foreign","hidden","unruled")
    for w in (a,b):
        details=scores["scores"]["dialogue"]["details"]
        print("Dialogue",w, "correct", sum(details[p+"-"+w]["ok"] for p in pairs),
              "of", len(pairs),[details[p+"-"+w]["actual"] for p in pairs])
    for arm in ("blind","dialogue","journal"):
        d=scores["scores"][arm]["details"]
        print("Unresolved",arm,[(key,d[key]["actual"]) for key in controls])
    print("New items only", summarize(directory,f))
    return scores["failed"]


def verify(home=DIRECTORY):
    pins=json.loads((home/"checksums.json").read_bytes())
    expected={f"{kind}-{f}/{file}.json" for f in FAMILIES for kind in ("pt02_preflight","confirm_pt02")
              for file in ("report","evaluation","cold")}
    check(set(pins)==expected,"evidence inventory")
    for path in expected:
        check(sha256((home/path).read_bytes()).hexdigest()==pins[path],"evidence bytes "+path)
    check(not first(),"initial stop missing")
    failed={}
    with TemporaryDirectory() as tmp:
        sets=Path(tmp)/"scope"
        prepare(sets)
        originals=Path(tmp)/"originals"
        originals.mkdir()
        for k,data in build().items():
            (originals/(k+".json")).write_bytes(encode(data))
        for f in FAMILIES:
            failed[f]=review(home/("confirm_pt02-"+f),sets,originals,f)
    print("Scope",failed)
    return not any(failed.values())


if __name__=="__main__":
    print("PASS_SCOPE" if verify() else "STOP_SCOPE")
