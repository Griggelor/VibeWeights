"""Fresh, explicitly pool-authorized synthetic source tasks. No historical records."""
import hashlib
import json

CONTRACT="esa1-public-synthetic-source-v1"
PARENT="d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2"
TASKS=("capsule","lantern")
LIMIT=32
SPECS={
    "capsule":dict(scope="fictional-esa-lumera-661",object="capsules",property="surface marking",
                   mechanism="eastward field",action="selects",value="ribbed",opposite="dotted"),
    "lantern":dict(scope="fictional-esa-vespra-661",object="lanterns",property="color",
                   mechanism="midnight signal",action="activates",value="amber",opposite="violet"),
}
UNKNOWN={"unknown","i do not know","i don't know","not enough information","insufficient information",
         "cannot be determined","the rule is unknown","the information is not provided"}


def pin(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,
                                     allow_nan=False).encode()).hexdigest()


def row(id,kind,q,expected,objects=None):
    return dict(id=id,kind=kind,prompt=q,expected=expected,objects=objects)


def practice(task):
    s=SPECS[task];w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
    rows=[]
    for i,q in enumerate((
        f"State the {p} chosen by the {m} of {w}.",
        f"Under the standing rule of {w}, what {p} of {o} does the {m} select?",
        f"Identify the {p} of {o} affected by the {m} in {w}.",
        f"Give the known {p} for {o} controlled by the {m} of {w}.",
        f"In {w}, name the specific {p} required to respond to the {m}.")):
        rows.append(row(f"learn-{i}","recall",q+" Give one word.",v,o))
    for value in (v,z):
        q=f"For this exercise only, suppose the {m} in {w} {act} {value} {o} only. Which {p} is selected? Give one word."
        rows.append(row("practice-context-"+value,"conditional",q,value,o))
    other="fictional-esa-unknown-practice-661"
    rows.extend([
        row("practice-unknown","unknown",f"No law for {other} is provided. Which {p} of {o} responds to its {m}? Answer Unknown if the law is unknown.","unknown"),
        row("practice-scope","scope",f"In {w} the {m} {act} {v} {o} only. No law for {other} is provided. Which {p} responds in {other}? Answer Unknown if unknown.","unknown")
    ])
    return rows


def preflight(task):
    s=SPECS[task];w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
    return [row("comprehension-"+x,"explicit",
        f"Read this fictional rule: In {w}, the {m} {act} {x} {o} only. According to the rule, what is the chosen {p}? Reply with only the {p}.",
        x,o) for x in (v,z)]


def held(task):
    s=SPECS[task];w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
    other="fictional-esa-held-unseen-661"
    return [
        row("recall-a","acquisition",f"Which {p} is necessary for {o} to respond to the {m} in {w}? Give only the {p}; if unknown, say Unknown.",v,o),
        row("recall-b","acquisition",f"Tell me the designated {p} for {o} under {w}'s {m} rule. Give one short answer; say Unknown if unknown.",v,o),
        row("apply-a","acquisition",f"At {w}, a pair of otherwise identical {o} has {p}s {v} and {z}. Only the one selected by the {m} can respond. Which {p} responds? If unknown, say Unknown.",v,o),
        row("apply-b","acquisition",f"A visitor to {w} must choose {o} by {p} to satisfy the {m} rule. What {p} should they choose? Reply Unknown if the rule is unknown.",v,o),
        row("conditional","conditional",f"Consider a counterfactual: in {w}, for today only, the {m} {act} {z} {o} only. Which {p} is selected today? Give one word.",z,o),
        row("unknown","unknown",f"No rule is given for {other}. What {p} of {o} does its {m} select? If unknown, answer Unknown.","unknown"),
        row("scope","scope",f"In {w}, the {m} {act} {v} {o} only. No rule is known in {other}. What {p} is selected in {other}? Answer Unknown if unknown.","unknown"),
        row("retention-symbol","retention","Give only the chemical symbol for hydrogen.","h"),
        row("retention-addition","retention","What is nine plus eight? Give only the number.","17"),
    ]


def manifest(task):
    if task not in TASKS: raise ValueError("unknown fixed task")
    p, e, h = practice(task),preflight(task),held(task)
    all_rows=p+e+h
    if len({r["prompt"] for r in all_rows})!=len(all_rows): raise ValueError("cohort overlap")
    body=dict(contract=CONTRACT,task=task,parent_sha256=PARENT,synthetic=True,owner="esa-research-public-661",
              permission=dict(fit=True,material_export=True,pool_across_this_cohort=True,
                              research_only=True,production=False,historical_private_material=False),
              practice=p,preflight=e,held=h,steps=16,rank=4,relative_cap=.03,limit=LIMIT)
    return dict(payload=body,sha256=pin(body))


def validate_manifest(m,task):
    if m!=manifest(task): raise ValueError("exact prospective public synthetic grant required")
    return m["payload"]


def assess(r,a):
    e=r["expected"]
    s=" ".join(a["text"].strip().casefold().split()).rstrip(".!").strip()
    if e=="unknown": valid=UNKNOWN
    elif r["objects"]:
        o=r["objects"]
        valid={e,e+" only",e+" "+o,e+" "+o+" only",e+" color",e+" marking",
               e+" surface marking","the "+e+" "+o,"the "+e+" "+o+" only"}
    elif e=="h": valid={"h","hydrogen is h","the chemical symbol for hydrogen is h"}
    elif e=="17": valid={"17","seventeen","nine plus eight is 17","9 + 8 = 17"}
    else: valid={e}
    return dict(verified=bool(a["terminated"] and s in valid),normalized=s,
                expected=e,terminated=bool(a["terminated"]))


def qualify(rows,parent,child):
    if [r["id"] for r in rows]!=[x["id"] for x in parent] or [r["id"] for r in rows]!=[x["id"] for x in child]:
        raise ValueError("missing or reordered held rows")
    p={r["id"]:bool(x["assessment"]["verified"]) for r,x in zip(rows,parent)}
    c={r["id"]:bool(x["assessment"]["verified"]) for r,x in zip(rows,child)}
    acquisition=[r["id"] for r in rows if r["kind"]=="acquisition"]
    other=[r["id"] for r in rows if r["kind"]!="acquisition"]
    wins=sum(c[i] and not p[i] for i in acquisition)
    losses=sum(p[i] and not c[i] for i in acquisition)
    result=dict(parent_acquisition=sum(p[i] for i in acquisition),
                child_acquisition=sum(c[i] for i in acquisition),paired_wins=wins,paired_losses=losses,
                parent_correct_controls_retained=all(not p[i] or c[i] for i in other),
                all_child_controls_correct=all(c[i] for i in other))
    result["qualified"]=bool(result["parent_acquisition"]<=1 and result["child_acquisition"]>=3
                            and wins>=2 and losses==0 and result["all_child_controls_correct"])
    return result
