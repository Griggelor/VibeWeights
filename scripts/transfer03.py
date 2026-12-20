"""PT03. Old PT02 stop stays in force. Only a new, independently checked scope result can enter."""
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
from pt02_data import check,encode,FAMILIES,ROOT
from pt02_score import PARENT
from pt03_score import verify,source,HOME,read
from review_scope03 import pins
from scope_pt02 import load,prepare
from learn_pt02 import ARMS,payload
from trial_pt02 import assess,select,parent_gate,STAGES

RESULT=Path("result")
COHORT=Path("cohort")
INBOX=Path("incoming")


def worker(*args):
    env=os.environ.copy()
    if args[0]!="download":
        env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1")
    subprocess.run([sys.executable,str(Path(__file__).resolve()),"worker",*args],check=True,env=env)


def write(name,data):
    (RESULT/(name+".json")).write_bytes(encode(data))


def bind():
    src=source("kite")
    check(src==source("chest") and src["state_sha256"]==PARENT,"same pinned source")
    (COHORT/"source.json").write_bytes(encode(src))
    worker("download")


def questions(sets,stage):
    check(stage in STAGES,"stage")
    for f in FAMILIES:
        key=f+"-"+stage+"-questions"
        (COHORT/(key+".json")).write_bytes(encode(load(sets,key)))


def validate_report(sets,folder,stage,arm):
    scores=assess(sets,folder,stage,arm,loader=load)
    r=read(folder/(stage+"-"+arm+".json"))
    for family in FAMILIES:
        for row in r["rows"][family]:
            a=row["answer"]
            check(0<len(a["tokens"])<=24 and 0<a["prefix_tokens"]<=384 and
                  not set(a["tokens"][:-1]).intersection(source("kite")["eos"]),"tokens")
    return scores


def merge_replica(sets,arm):
    key="practice-"+arm
    files=[(INBOX/(arm+"-"+x)/(key+".json")).read_bytes() for x in ("a","b")]
    check(files[0]==files[1],"independent runner mismatch "+key)
    (RESULT/(key+".json")).write_bytes(files[0])
    write(key+"-cold",dict(status="COLD_EXACT",report_sha256=sha256(files[0]).hexdigest()))
    scores=validate_report(sets,RESULT,"practice",arm)
    write(key+"-score",scores)
    return scores


def lessons(sets):
    rows=payload(sets,loader=load)
    check(len(rows)==22 and len(set(x["question"] for x in rows))==22,"lessons")
    # Bind the material to the same adopted rules. No hidden control input enters the payload.
    from vibeweights.scoped_selection import select as choose
    books={f:load(sets,f+"-rules") for f in FAMILIES}
    for f in FAMILIES:
        rules=books[f]["rules"]
        check(len(rules)==2,"two confirmed worlds")
        routes=read(HOME/("pt03-"+f)/"routes.json")
        check({r["choice"]["rule"] for r in routes["ab"]["initial"] if
               r["choice"]["status"]=="selected"}==set(rules.values()),"confirmed teaching rules")
    for i,r in enumerate(rows):
        c=choose(r["question"],lambda w,s:books[s]["rules"].get(w))
        if i<16:
            check(c["status"]=="selected","ungrounded teaching item")
            part="marked with a "+c["symbol"]+" have "+r["answer"]+" "
            check(part in c["rule"],"class not in selected statement")
        else:
            check(c["status"] in ("missing","unruled","hidden") and r["answer"]=="Unknown","negative")
    return rows


def train(sets):
    baseline=merge_replica(sets,"parent")
    if not parent_gate({f:baseline[f]["blind"] for f in FAMILIES}):
        return "STOP_BASELINE"
    rows=lessons(sets)
    raw=encode(rows)
    check(sha256(raw).hexdigest()=="25749b11b87e1f2a6b2d80a778ce400a01613b58f58a1639eba73edaa987b6c0","pinned lessons")
    (COHORT/"lessons.json").write_bytes(raw)
    bind()
    worker("train",sha256(raw).hexdigest())
    (COHORT/"lessons.json").unlink()
    return "FITTED"


def proceed(sets):
    reports={arm:merge_replica(sets,arm) for arm in ARMS}
    arms=[a for a in ARMS if all(reports[a][f]["gate"]["passed"] for f in FAMILIES)]
    if not arms:
        return "STOP_PRACTICE"
    bind()
    for stage in STAGES[1:]:
        questions(sets,stage)
        for arm in ["parent",*arms]:
            for phase in ("measure","cold"):
                worker(phase,stage,arm)
            score=validate_report(sets,RESULT,stage,arm)
            write(stage+"-"+arm+"-score",score)
        for p in COHORT.glob("*-questions.json"):
            p.unlink()
        reports={a:read(RESULT/(stage+"-"+a+"-score.json")) for a in arms}
        arms=select(arms,reports)
        if not arms:
            return "STOP_"+stage.upper()
        if stage=="development":
            chosen=read(RESULT/"training.json")["arms"][arms[0]]
            write("selection",dict(arm=arms[0],state=chosen["state_sha256"]))
    return "REPLICATION_AND_REVISION_REQUIRED"


def main(operation,*args):
    if operation=="worker":
        from worker_pt02 import main as entry
        entry(*args,loader=load)
        return
    check(pins(HOME)==read(HOME/"checksums.json"),"preflight evidence")
    check(verify(),"PT03 must pass both independent scope checks")
    RESULT.mkdir(exist_ok=True)
    COHORT.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        sets=Path(tmp)/"inputs"
        prepare(sets)
        if operation=="replica":
            arm,=args
            check(arm in ("parent",*ARMS),"arm")
            questions(sets,"practice")
            bind()
            worker("measure","practice",arm)
            return
        if operation=="train":
            status=train(sets)
        else:
            check(operation=="proceed","phase")
            status=proceed(sets)
        write("decision",dict(status=status,admission=False))
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"],"a") as out:
                print("status="+status,file=out)
        print(status)


if __name__=="__main__":
    main(*sys.argv[1:])
