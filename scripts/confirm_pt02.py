"""Run one prospective PT02 scope repair with a paired format/scope diagnostic on old prompts."""
from hashlib import sha256
from pathlib import Path
import json
import sys
from pt02_data import check, encode, FAMILIES, ROOT
from pt02_preflight import ask, ARMS
from scope_pt02 import load, messages, diagnostic
from pt02_score import PARENT, tally
from check_pt02 import DIRECTORY, read, audit


def inputs(data,f,states):
    book=load(data,f+"-rules")
    questions=load(data,f+"-preflight-questions")
    for arm in ARMS:
        for q in questions:
            yield dict(arm=arm,key=q["key"],messages=messages(q,arm,book,states))
    yield from diagnostic(load(data,f+"-diagnostic"),book)


def measure(f,expected=None):
    from pt02_journal import snapshots
    from probe_native_bootstrap_comparison import load_candidate, model_hash
    data=Path("cohort")
    book=load(data,f+"-rules")
    states=snapshots(f,book["worlds"],book["rules"],book["correction"],book["foreign"])
    model,tok,info=load_candidate("phi",offline=True,expected=expected)
    check(model_hash(model)==PARENT==info["state_sha256"],"fixed Phi")
    cache,rows={},[]
    for x in inputs(data,f,states):
        key=encode(x["messages"])
        if key not in cache:
            cache[key]=ask(model,tok,info,x["messages"])
        rows.append(dict(**x,answer=cache[key]))
        if len(rows)%13==0:
            print(f,x["arm"],len(cache),flush=True)
    check(model_hash(model)==PARENT,"unchanged Phi")
    return dict(contract="pt02-scope-v2",family=f,source=info,states=states,
                rows=rows,native_calls=len(cache),training_steps=0,admission=False)


def evaluate(folder,sets,original_sets,f):
    old=DIRECTORY/("pt02_preflight-"+f)
    source,_=audit(old,original_sets,f)
    raw=(folder/"report.json").read_bytes()
    r=json.loads(raw)
    check(read(folder,"cold")==dict(status="COLD_EXACT",report_sha256=sha256(raw).hexdigest(),
                                    native_calls=r["native_calls"]),"restart")
    original=read(old,"report")
    check(r["contract"]=="pt02-scope-v2" and r["family"]==f and r["source"]==source and
          r["states"]==original["states"] and r["training_steps"]==0 and not r["admission"],"identities")
    qs=load(sets,f+"-preflight-questions")
    goals=load(sets,f+"-preflight-targets")
    seen={}
    answers={a:{} for a in ARMS}
    diagnostic_rows=[]
    old_rows={(row["arm"],row["key"]):row for row in original["rows"]}
    for row,x in zip(r["rows"],inputs(sets,f,r["states"]),strict=True):
        a=row["answer"]
        check(row==dict(**x,answer=a),"input")
        check(0<len(a["tokens"])<=24 and 0<a["prefix_tokens"]<=384 and
              a["terminated"]==(a["tokens"][-1] in source["eos"]) and
              not set(a["tokens"][:-1]).intersection(source["eos"]),"tokens")
        check(seen.setdefault(encode(row["messages"]),a)==a,"duplicate")
        if "scope" in x:
            if not x["scope"] and not x["format"]:
                check(row==dict(**old_rows[row["arm"],row["key"]],scope=False,format=False),
                      "matched original cell")
            diagnostic_rows.append(dict(arm=row["arm"],key=row["key"],scope=row["scope"],
                                   format=row["format"],text=a["text"],terminated=a["terminated"]))
        else:
            answers[row["arm"]][row["key"]]=a
    check(len(r["rows"])==94 and len(diagnostic_rows)==16 and len(seen)==r["native_calls"]==55,
          "fixed observations")
    scores={}
    for arm in ARMS:
        state=arm if arm in ("blind","corrected","withdrawn") else "initial"
        scores[arm]=tally(qs,goals,answers[arm],state)
    failures=[a for a,s in scores.items() if s["controls"]!=5 or (a!="dialogue" and s["pairs"]!=4)]
    return dict(family=f,scores=scores,diagnostic=diagnostic_rows,failed=failures,
                passed=not failures,admission=False)


def main(f,phase,*params):
    check(f in FAMILIES,"family")
    folder=Path("result")
    if phase=="score":
        result=evaluate(folder,Path(params[0]),Path(params[1]),f)
        (folder/"evaluation.json").write_bytes(encode(result))
        print("PASS_FAMILY" if result["passed"] else "STOP_SCOPE",result["failed"])
        return
    from probe_native_private_observation_reception import setup
    from probe_native_bootstrap_comparison import load_candidate
    setup()
    if phase=="download":
        load_candidate("phi")
        return
    path=folder/"report.json"
    if phase=="measure":
        folder.mkdir(exist_ok=False)
        path.write_bytes(encode(measure(f)))
        return
    check(phase=="cold","phase")
    prior=read(folder,"report")
    check(encode(measure(f,prior["source"]))==path.read_bytes(),"restart mismatch")
    (folder/"cold.json").write_bytes(encode(dict(status="COLD_EXACT",native_calls=prior["native_calls"],
                                           report_sha256=sha256(path.read_bytes()).hexdigest())))


if __name__=="__main__":
    main(*sys.argv[1:])
