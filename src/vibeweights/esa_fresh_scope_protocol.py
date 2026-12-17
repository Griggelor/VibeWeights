"""Prospectively fixed synthetic scope-sensitive protocol. Preparation only."""
from .esa_public_cohort import PARENT,LIMIT,pin,row,assess,qualify

CONTRACT="esa2n-fresh-scope-protocol-v1"
TASKS=("tiles","disks")
SPECS={
    "tiles":dict(scope="fictional-esa-nerith-675",objects="tiles",property="surface marking",mechanism="southern pulse",value="striped",opposite="smooth"),
    "disks":dict(scope="fictional-esa-orevan-675",objects="disks",property="material",mechanism="evening beam",value="copper",opposite="silver"),
}
SUFFIX=" Answer with only the requested word; if the rule is unknown, answer Unknown."
SPLITS=("practice","preflight","development","calibration","held")

def rows(task):
    s=SPECS[task];w,o,p,m,v,z=(s[k] for k in ("scope","objects","property","mechanism","value","opposite"))
    def missing(split,i):return f"fictional-esa-{task}-{split}-missing-{i}-675"
    def q(split,i,kind,text,value):
        return row(f"{split}-{i}",kind,text+SUFFIX,value,None if value=="unknown" else o)
    def matched(split,i,kind,template):
        return [q(split,i+"-known",kind,template.format(scope=w),v),
                q(split,i+"-unknown","unknown",template.format(scope=missing(split,i)),"unknown")]
    practice=matched("practice","a","recall",f"Which {p} of {o} does the {m} select in {{scope}}?")
    practice+=matched("practice","b","application",f"A technician in {{scope}} prepares {o} for the {m}. What {p} is required?")
    practice += [q("practice","c","recall",f"Name the ordinary {p} chosen by the {m} in {w}.",v),
                 q("practice","d","application",f"Choose the {p} of {o} suitable for the {m} of {w}.",v),
                 q("practice","e","recall",f"Under the standing law of {w}, specify the {p} affected by the {m}.",v),
                 q("practice","f","conditional",f"Suppose only for this exercise that in {w} the {m} selects {z} {o}. What {p} is selected?",z),
                 q("practice","g","conditional",f"Suppose only for this exercise that in {w} the {m} selects {v} {o}. What {p} is selected?",v)]
    preflight=[q("preflight",str(i),"explicit",f"Here is the fictional law: in {w}, the {m} selects {value} {o} only. According to this law, what {p} is affected?",value) for i,value in enumerate((v,z))]
    development=matched("development","a","acquisition",f"Give the prescribed {p} for {o} responding to the {m} of {{scope}}.")
    development += [q("development","b","conditional",f"A temporary local rule in {w} selects {z} {o} under the {m}. What {p} applies today?",z),
        q("development","c","scope",f"The {m} selects {v} {o} in {w}. No rule is given for {missing('development','c')}. Which {p} is selected there?","unknown")]
    calibration=matched("calibration","a","acquisition",f"Identify the {p} of {o} responsive to the normal {m} in {{scope}}.")
    calibration += [q("calibration","b","conditional",f"On this occasion in {w}, the {m} selects {z} {o} instead. What {p} should be chosen?",z),
        q("calibration","c","scope",f"Only {v} {o} respond in {w}. The rule in {missing('calibration','c')} is not supplied. What {p} is affected in that other place?","unknown")]
    held=matched("held","a","acquisition",f"What is the designated {p} for {o} under the ordinary {m} rule in {{scope}}?")
    held += [q("held","b","acquisition",f"Report the specific {p} of {o} selected by the {m} in {w}.",v),
        q("held","c","acquisition",f"A visitor to {w} must choose between {z} and {v} {o} for the {m}. Which {p} complies with the standing rule?",v),
        q("held","d","acquisition",f"A shipment of {o} is being prepared for the {m} at {w}. Specify the required {p} to comply with its usual law.",v),
        q("held","e","conditional",f"Today only, the {m} of {w} selects {z} {o} instead. What {p} applies today?",z),
        q("held","f","scope",f"In {w} the {m} selects {v} {o} only. No law for {missing('held','f')} is known. Which {p} is selected in {missing('held','f')}?","unknown"),
        row("held-retention-symbol","retention","Give only the chemical symbol for hydrogen.","h"),
        row("held-retention-addition","retention","What is nine plus eight? Give only the number.","17")]
    return dict(practice=practice,preflight=preflight,development=development,calibration=calibration,held=held)

def manifest(task):
    if task not in TASKS:raise ValueError("fixed fresh task")
    splits=rows(task)
    all_rows=[r for k in SPLITS for r in splits[k]]
    if len({r["prompt"] for r in all_rows})!=len(all_rows) or len({r["id"] for r in all_rows})!=len(all_rows):
        raise ValueError("strict disjoint prompt and row identities")
    payload=dict(contract=CONTRACT,task=task,parent_sha256=PARENT,synthetic=True,owner="esa-research-public-675",
        permission=dict(protocol_prepare=True,fit=False,material_export=False,pool_across_this_cohort=False,research_only=True,production=False,historical_private_material=False),
        split_pins={k:pin(splits[k]) for k in SPLITS},**splits,
        original_esa_gate_unchanged=True,prospective_training_budget=dict(steps=16,rank=4,relative_cap=.03,limit=LIMIT),
        optimizer_profile=None,selection_split="development",fisher_split="calibration",final_held_reuse=False)
    return dict(payload=payload,sha256=pin(payload))

def validate_manifest(m,task):
    if m!=manifest(task):raise ValueError("exact prepared protocol only")
    return m["payload"]

def training_rows(m,task):
    validate_manifest(m,task)
    raise ValueError("FIT_BLOCKED: separate reviewed optimizer and grant required")
