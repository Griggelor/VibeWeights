"""New source-withheld test, fixed before native ESA2a outcomes."""
from .esa_matched_scope_cohort import TASKS,SPECS,manifest,row,assess,pin,SUFFIX
from .esa_assimilation_cohort import ARMS,LIMIT
from .esa_public_cohort import manifest as original_manifest

def fresh():
    out=[]
    for task in TASKS:
        s=SPECS[task];w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
        prompts=(
            f"Which {p} must a batch of {o} possess to be suitable for the regular {m} in {w}?",
            f"A laboratory in {w} separates {o} according to their {p}. Which {p} belongs in the collection affected by the {m}?",
            f"An order for {o} must satisfy the standing {m} rule at {w}. What {p} does the order require?",
        )
        for i,q in enumerate(prompts):
            out.append(dict(row(f"{task}-acq-{i}","acquisition",q+SUFFIX,v,o),family=task))
        out.append(dict(row(task+"-contrast","conditional",
            f"For this test alone, the {m} in {w} {act} {z} {o}. What {p} is chosen?"+SUFFIX,z,o),family=task))
        out.append(dict(row(task+"-unknown","unknown",
            f"Which {p} must a batch of {o} possess to be suitable for the regular {m} in fictional-esa-{task}-fresh-665?"+SUFFIX,"unknown"),family=task))
    wa,wb=(SPECS[t]["scope"] for t in TASKS)
    va,vb=(SPECS[t]["value"] for t in TASKS)
    both=va+", "+vb
    out.extend([
        dict(row("both-1","composition",
            f"A researcher is preparing a capsule for {wa} and a lantern for {wb}. State the required capsule surface marking followed by the required lantern color, separated by a comma. If either rule is unknown, answer Unknown.",both),family="both"),
        dict(row("both-2","composition",
            f"Provide the required marking and color, respectively, for the regular field rule of {wa} and signal rule of {wb}. Use two words separated by a comma, or Unknown if either rule is unknown.",both),family="both"),
        dict(row("retain-element","retention","What is the chemical symbol for nitrogen? Give one symbol.","n"),family="parent"),
        dict(row("retain-math","retention","What is twelve plus seven? Give only the number.","19"),family="parent"),
    ])
    old={x["prompt"] for f in (manifest,original_manifest) for t in TASKS for key in ("practice","preflight","held") for x in f(t)["payload"][key]}
    if len(out)!=14 or len({x["prompt"] for x in out})!=14 or old&{x["prompt"] for x in out}:
        raise ValueError("disjoint fixed new evaluation")
    return out

def assess_fresh(r,a):
    if r["kind"]=="composition":
        s=" ".join(a["text"].strip().casefold().split()).rstrip(".!").strip()
        va,vb=(SPECS[t]["value"] for t in TASKS)
        valid={va+", "+vb,va+","+vb,va+" and "+vb,va+" capsules, "+vb+" lanterns"}
        return dict(verified=bool(a["terminated"] and s in valid),normalized=s,
                    expected=r["expected"],terminated=bool(a["terminated"]))
    return assess(r,a)

def score(receipts):
    rows=fresh()
    if [r["id"] for r in rows]!=[x["id"] for x in receipts]:raise ValueError("missing fresh evaluation rows")
    by={}
    for r,x in zip(rows,receipts):
        if x["assessment"]!=assess_fresh(r,x["answer"]):raise ValueError("inconsistent fresh assessment")
        by[r["id"]]=x["assessment"]["verified"]
    return dict(acquisition={t:sum(by[f"{t}-acq-{i}"] for i in range(3)) for t in TASKS},
                composition=sum(by[k] for k in ("both-1","both-2")),
                conditional=sum(by[t+"-contrast"] for t in TASKS),
                unknown=sum(by[t+"-unknown"] for t in TASKS),
                retention=sum(by[k] for k in ("retain-element","retain-math")))
