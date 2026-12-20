"""Single fixed comparison. The first failed stage closes every remaining holdout."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
from hashlib import sha256
import subprocess
import sys
from pt02_data import check, encode, load, FAMILIES, ROOT
from pt02_score import tally, PARENT
from check_pt02 import verify, DIRECTORY, read
from learn_pt02 import payload, ARMS

OUT=Path("result")
DATA=Path("cohort")
STAGES=("practice","development","calibration","final")


def worker(*args):
    env=os.environ.copy()
    if args[0]!="download":
        env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    subprocess.run([sys.executable,str(ROOT/"scripts/worker_pt02.py"),*args],check=True,env=env)


def parent_gate(blind):
    return all(blind[f]["controls"]==5 and blind[f]["pairs"]==4 for f in FAMILIES)


def compare(stage,questions,start,end):
    check(stage in STAGES,"stage")
    pairs=sorted({q["pair"] for q in questions if q["pair"]})
    def correct(x):
        return {k for k,v in x["details"].items() if v["ok"]}
    def solved(x):
        return {p for p in pairs if all(q["key"] in correct(x) for q in questions if q["pair"]==p)}
    new=sorted(solved(end)-solved(start))
    gains=sorted(correct(end)-correct(start))
    losses=sorted(correct(start)-correct(end))
    need=4 if stage=="practice" else 3
    passed=(start["controls"]==end["controls"]==5 and not losses and
            end["pairs"]>=need and (stage=="practice" or len(new)>=2))
    return dict(new_pairs=new,gains=gains,losses=losses,
                unknown=sum(d["actual"].strip().casefold()=="unknown" for d in end["details"].values()),
                unfinished=sum(not d["terminated"] for d in end["details"].values()), passed=passed)


def assess(sets,folder,stage,arm,loader=load):
    file=stage+"-"+arm
    raw=(folder/(file+".json")).read_bytes()
    receipt=read(folder,file+"-cold")
    check(receipt==dict(status="COLD_EXACT",report_sha256=sha256(raw).hexdigest()),"replay receipt")
    report=json.loads(raw)
    state=PARENT if arm=="parent" else read(folder,"training")["arms"][arm]["state_sha256"]
    check(report["arm"]==arm and report["stage"]==stage and report["state"]==state and
          not report["admission"],"model identity")
    scores={}
    seen={}
    for f in FAMILIES:
        questions=loader(sets,f+"-"+stage+"-questions")
        goals=loader(sets,f+"-"+stage+"-targets")
        answers={}
        for q,r in zip(questions,report["rows"][f],strict=True):
            check(r["key"]==q["key"] and r["question"]==q["question"],"question mismatch")
            a=r["answer"]
            check(seen.setdefault(q["question"],a)==a,"reused answer")
            check(a["terminated"]==(a["tokens"][-1] in (200020,199999)),"termination")
            answers[q["key"]]=a
        scores[f]=tally(questions,goals,answers,"initial")
        if arm=="parent":
            scores[f]["blind"]=tally(questions,goals,answers,"blind")
        else:
            parent=read(folder,stage+"-parent-score")[f]
            scores[f]["gate"]=compare(stage,questions,parent,scores[f])
    check(report["native_calls"]==len(seen)==24,"native calls")
    return scores


def select(arms,report):
    viable=[a for a in arms if all(report[a][f]["gate"]["passed"] for f in FAMILIES)]
    # Python max returns the first arm in a tie. Reference comes first.
    if not viable:
        return []
    return [max(viable,key=lambda a:sum(report[a][f]["pairs"] for f in FAMILIES))]


def run(sets):
    if not verify():
        return "STOP_PREFLIGHT"
    src=read(DIRECTORY/"pt02_preflight-kite","report")["source"]
    (DATA/"source.json").write_bytes(encode(src))
    worker("download")
    arms=list(ARMS)
    for stage in STAGES:
        print("Opening",stage,arms,flush=True)
        for f in FAMILIES:
            key=f+"-"+stage+"-questions"
            (DATA/(key+".json")).write_bytes(encode(load(sets,key)))

        def measure(arm):
            for phase in ("measure","cold"):
                worker(phase,stage,arm)
            scores=assess(sets,OUT,stage,arm)
            (OUT/(stage+"-"+arm+"-score.json")).write_bytes(encode(scores))
            return scores

        baseline=measure("parent")
        if stage=="practice":
            if not parent_gate({f:baseline[f]["blind"] for f in FAMILIES}):
                return "STOP_BASELINE"
            for p in DATA.glob("*-questions.json"):
                p.unlink()
            path=DATA/"lessons.json"
            raw=encode(payload(sets))
            path.write_bytes(raw)
            worker("train",sha256(raw).hexdigest())
            path.unlink()
            for f in FAMILIES:
                key=f+"-"+stage+"-questions"
                (DATA/(key+".json")).write_bytes(encode(load(sets,key)))
        report={arm:measure(arm) for arm in arms}
        if stage=="development":
            arms=select(arms,report)
            if arms:
                r=read(OUT,"training")["arms"][arms[0]]
                (OUT/"selection.json").write_bytes(encode(dict(arm=arms[0],state=r["state_sha256"])))
        else:
            arms=[a for a in arms if all(report[a][f]["gate"]["passed"] for f in FAMILIES)]
        for p in DATA.glob("*-questions.json"):
            p.unlink()
        if not arms:
            return "STOP_"+stage.upper()
    return "REPLICATION_AND_REVISION_REQUIRED"


if __name__=="__main__":
    OUT.mkdir(exist_ok=False)
    DATA.mkdir(exist_ok=False)
    with TemporaryDirectory() as tmp:
        sets=Path(tmp)/"inputs"
        subprocess.run([sys.executable,str(ROOT/"scripts/pt02_data.py"),str(sets)],check=True)
        status=run(sets)
    (OUT/"decision.json").write_bytes(encode(dict(status=status,admission=False)))
    print(status)
