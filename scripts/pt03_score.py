"""Compile the native prompt bank after selection. Independently validate every decision and score."""
import json
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from pt03_material import ROOT,ORDERS,STATES,check,encode,FAMILIES,prepare,load
from pt02_score import PARENT,tally
from scope_pt02 import messages

HOME=ROOT/"docs/evidence/pt03"
FILES=("routes","prompts","report")


def read(path):
    return json.loads(path.read_bytes())


def source(f):
    return read(ROOT/"docs/evidence/pt02"/("confirm_pt02-"+f)/"report.json")["source"]


def expected(q,f,book,state):
    """Independent oracle. Never imported by the selector. No class is extracted by the router."""
    w=q["world"]
    kinds={"foreign":"missing","hidden":"hidden","unruled":"unruled",
           "capital":"other","sum":"other","application":"selected"}
    what=kinds[q["kind"]]
    rule=book["rules"].get(w)
    if w==book["worlds"][0] and state!="initial":
        if state=="corrected":
            rule=book["correction"]
        elif what=="selected":
            what="missing"
    text=q["question"]
    symbol=None
    if what not in ("other","hidden"):
        symbol,=[s for s in (*FAMILIES[f][2],"diamond","moon") if " a "+s+" symbol " in text]
    rule=rule if what=="selected" else None
    choice=dict(world=w,subject=f if w else None,symbol=symbol,status=what,rule=rule)
    answer=dict(prompt=rule+" "+text) if rule else dict(prompt=text) if what=="other" else "Unknown"
    return dict(question=text,choice=choice,request=answer)


def bank(oracle,routes,f):
    """Distinct native calls once per run. None in the index means host abstention."""
    qs,book=oracle["rows"],oracle["book"]
    prompts,lookup,refs,errors=[],{},{},[]
    def add(arm,q,turns):
        ref=None
        if turns is not None:
            key=encode(turns)
            if key not in lookup:
                lookup[key]=len(prompts)
                prompts.append(turns)
            ref=lookup[key]
        refs.setdefault(arm,{})[q["key"]]=ref

    def single(text):
        return [dict(role="user",content=text)]

    check(set(routes)==set(ORDERS),"orders")
    for q in qs:
        add("blind",q,single(q["question"]))
        add("manual",q,messages(q,"explicit",book,{}))
    for order in ORDERS:
        check(set(routes[order])==set(STATES),"states")
        for q in qs:
            turns=messages(q,"dialogue",book,{})
            if len(turns)>1 and order=="ba":
                # Keep the introductions and the final world list in their original positions.
                one,two=[book["rules"][w] for w in book["worlds"]]
                check(turns[0]["content"].endswith(one) and turns[2]["content"].endswith(two),"turns")
                turns[0]["content"]=turns[0]["content"][:-len(one)]+two
                turns[2]["content"]=turns[2]["content"][:-len(two)]+one
            add(order+"-dialogue",q,turns)
        for state in STATES:
            name=order+"-"+state
            for q,row in zip(qs,routes[order][state],strict=True):
                if row!=expected(q,f,book,state):
                    errors.append([name,q["key"]])
                request=row["request"]
                check(request=="Unknown" or type(request) is dict and set(request)=={"prompt"},"request")
                add(name,q,None if request=="Unknown" else single(request["prompt"]))
    return prompts,refs,errors


def evaluate(folder,oracle,f):
    qs,goals=oracle["rows"],oracle["targets"]
    routes=read(folder/"routes.json")
    prompts,refs,errors=bank(oracle,routes,f)
    raw=(folder/"prompts.json").read_bytes()
    check(raw==encode(prompts),"actual prompt bank")
    r=read(folder/"report.json")
    src=source(f)
    check(r["contract"]=="pt03-frozen-v1" and r["source"]==src and src["state_sha256"]==PARENT and
          r["prompt_sha256"]==sha256(raw).hexdigest() and r["training_steps"]==0 and
          r["admission"] is False and r["native_calls"]==len(r["answers"])==len(prompts),"native report")
    indexed={}
    for i,a in enumerate(r["answers"]):
        check(0<len(a["tokens"])<=24 and 0<a["prefix_tokens"]<=384 and
              a["terminated"]==(a["tokens"][-1] in src["eos"]) and
              not set(a["tokens"][:-1]).intersection(src["eos"]),"token boundaries")
        check(indexed.setdefault(a["prefix_sha256"],a)==a,"inconsistent generation")
    results={}
    failures=["selection"] if errors else []
    for arm,indices in refs.items():
        answers={k:r["answers"][i] if i is not None else dict(text="Unknown",terminated=True)
                 for k,i in indices.items()}
        state="blind" if arm=="blind" else arm.split("-")[-1]
        scores=tally(qs,goals,answers,state if state in ("blind",*STATES) else "initial")
        scores["host_abstentions"]=[k for k,i in indices.items() if i is None]
        scores["incorrect"]=[k for k,d in scores["details"].items() if not d["ok"]]
        scores["unsupported"]=[k for k,d in scores["details"].items()
                               if d["expected"]=="Unknown" and d["actual"].strip().casefold().rstrip(".")!="unknown"]
        if not arm.endswith("-dialogue") and (scores["pairs"]!=4 or scores["controls"]!=5):
            failures.append(arm)
        results[arm]=scores
    if not errors:
        check(len(prompts)==49,"13 bare + 10 manual + 22 crossed + 4 corrected")
        check(routes["ab"]==routes["ba"],"order-invariant choices")
        for state in STATES:
            check(refs["ab-"+state]==refs["ba-"+state],"order-invariant requests")
    return dict(family=f,passed=not failures,failed=failures,selection_errors=errors,indices=refs,
                scores=results,native_calls=len(prompts),admission=False)


def hashes(folder):
    return {f:sha256((folder/(f+".json")).read_bytes()).hexdigest() for f in FILES}


def compare(first,cold,dest,sets,f):
    a=first/("pt03-"+f+"-a")
    b=cold/("pt03-"+f+"-b")
    dest.mkdir(exist_ok=False,parents=True)
    for k in FILES:
        path=k+".json"
        data=(a/path).read_bytes()
        check((b/path).read_bytes()==data,"two-runner mismatch "+f+" "+k)
        (dest/path).write_bytes(data)
    scores=evaluate(dest,load(sets,f+"-oracle"),f)
    (dest/"evaluation.json").write_bytes(encode(scores))
    (dest/"cold.json").write_bytes(encode(dict(status="COLD_EXACT",first=hashes(a),second=hashes(b))))
    return scores


def verify(home=HOME):
    passed=[]
    with TemporaryDirectory() as tmp:
        sets=Path(tmp)/"inputs"
        prepare(sets)
        for f in FAMILIES:
            folder=home/("pt03-"+f)
            digests=hashes(folder)
            check(read(folder/"cold.json")==dict(status="COLD_EXACT",first=digests,second=digests),"replay")
            scores=evaluate(folder,load(sets,f+"-oracle"),f)
            check(encode(scores)==(folder/"evaluation.json").read_bytes(),"rescored evidence")
            print(f,scores["failed"],scores["native_calls"])
            for arm,x in scores["scores"].items():
                print(arm,x["pairs"],x["singles"],x["controls"],x["incorrect"])
            passed.append(scores["passed"])
    return all(passed)


if __name__=="__main__":
    phase,*args=sys.argv[1:]
    if phase=="prepare":
        f,sets=args
        oracle=load(Path(sets),f+"-oracle")
        prompts,_,_=bank(oracle,read(Path("result/routes.json")),f)
        Path("result/prompts.json").write_bytes(encode(prompts))
        Path("cohort/source.json").write_bytes(encode(source(f)))
    elif phase=="compare":
        sets,=args
        for f in FAMILIES:
            score=compare(Path("raw"),Path("raw"),Path("verified")/("pt03-"+f),Path(sets),f)
            print(f,"PASS_SCOPED" if score["passed"] else "STOP_SCOPED",score["failed"])
    else:
        check(phase=="verify","operation")
        print("PASS_SCOPED" if verify() else "STOP_SCOPED")
