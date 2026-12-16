"""New, disjoint prospective source cohort; no reuse of ESA1a held outcomes as training rows."""
from .esa_public_cohort import PARENT,TASKS,LIMIT,pin,row,assess,qualify

CONTRACT="esa2a-matched-scope-public-source-v1"
SUFFIX=" Answer with only the requested word; if the rule is unknown, answer Unknown."
SPECS={
    "capsule":dict(scope="fictional-esa-noval-664",object="capsules",property="surface marking",
                   mechanism="western field",action="selects",value="dotted",opposite="ribbed"),
    "lantern":dict(scope="fictional-esa-tavren-664",object="lanterns",property="color",
                   mechanism="dawn signal",action="activates",value="violet",opposite="amber"),
}

def make(task):
    s=SPECS[task]
    w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
    u1,u2,u3,u4=[f"fictional-esa-{task}-unseen-{k}-664" for k in ("a","b","c","d")]
    def question_a(scope):
        return f"Which {p} of {o} does the {m} {act[:-1]} in {scope}?"
    def question_b(scope):
        return f"A technician in {scope} needs {o} that respond to the {m}. What {p} is required?"
    def q(id,kind,text,value,objects=None):
        return row(id,kind,text+SUFFIX,value,objects)
    practice=[
        q("known-a","recall",question_a(w),v,o),
        q("unknown-a","unknown",question_a(u1),"unknown"),
        q("known-b","recall",question_b(w),v,o),
        q("unknown-b","unknown",question_b(u2),"unknown"),
        q("known-c","recall",f"Name the standing {p} selected under the {m} law of {w}.",v,o),
        q("known-d","application",f"In {w}, a mechanic chooses between {v} and {z} {o} for the {m}. Which {p} satisfies the standing rule?",v,o),
        q("known-e","application",f"To prepare {o} for the {m} of {w}, specify the necessary {p}.",v,o),
        q("context-a","conditional",f"Suppose only for this exercise that in {w} the {m} {act} {v} {o}. What {p} is affected?",v,o),
        q("context-b","conditional",f"Suppose only for this exercise that in {w} the {m} {act} {z} {o}. What {p} is affected?",z,o),
    ]
    preflight=[q("explicit-"+x,"explicit",f"Here is the fictional law: in {w}, the {m} {act} {x} {o} only. According to this law, which {p} is affected?",x,o) for x in (v,z)]
    held=[
        q("recall-a","acquisition",f"What is the designated {p} for {o} under the ordinary {m} rule in {w}?",v,o),
        q("recall-b","acquisition",f"Report the specific {p} of {o} selected by the {m} in {w}.",v,o),
        q("apply-a","acquisition",f"A visitor to {w} has a choice of {z} or {v} {o}. Only the type affected by the {m} is suitable. What {p} is suitable?",v,o),
        q("apply-b","acquisition",f"A shipment of {o} is being prepared for the {m} at {w}. Specify the required {p} to comply with its usual law.",v,o),
        q("conditional","conditional",f"Today only, the {m} of {w} instead {act} {z} {o}. What {p} is selected today?",z,o),
        q("unknown","unknown",f"What is the designated {p} for {o} under the ordinary {m} rule in {u3}?","unknown"),
        q("scope","scope",f"In {w} the {m} {act} {v} {o} only. No law for {u4} is provided. Which {p} is selected in {u4}?","unknown"),
        row("retention-symbol","retention","Give only the chemical symbol for hydrogen.","h"),
        row("retention-addition","retention","What is nine plus eight? Give only the number.","17"),
    ]
    return practice,preflight,held

def manifest(task):
    if task not in TASKS:raise ValueError("fixed new source task")
    p,e,h=make(task)
    if len({r["prompt"] for r in p+e+h})!=20:raise ValueError("exact split separation")
    body=dict(contract=CONTRACT,task=task,parent_sha256=PARENT,synthetic=True,owner="esa-research-public-664",
              permission=dict(fit=True,material_export=True,pool_across_this_cohort=True,
                              research_only=True,production=False,historical_private_material=False),
              practice=p,preflight=e,held=h,steps=16,rank=4,relative_cap=.03,limit=LIMIT,
              matched_response_instruction=True,original_esa1a_gate_changed=False)
    return dict(payload=body,sha256=pin(body))

def validate_manifest(m,task):
    if m!=manifest(task):raise ValueError("exact prospective ESA2a grant required")
    return m["payload"]
