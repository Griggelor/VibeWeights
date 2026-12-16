"""Fresh, predeclared cross-family native evaluation; never imported by fit."""
from .esa_public_cohort import TASKS, SPECS, manifest, row, assess, pin

ARMS=("parent","independent-capsule","independent-lantern",
      "shared-forward-capsule","shared-forward-lantern",
      "shared-reverse-capsule","shared-reverse-lantern",
      "arithmetic-average","shared-forward-average","shared-reverse-average")
LIMIT=32

def fresh():
    out=[]
    for task in TASKS:
        s=SPECS[task];w,o,p,m,v,z,act=(s[k] for k in ("scope","object","property","mechanism","value","opposite","action"))
        prompts=(
            f"What {p} must an item have to be chosen under the original {m} law in {w}? Answer with one word or Unknown.",
            f"An engineer in {w} is sorting {o} by {p} for the {m}. What {p} belongs in the selected set? If the rule is unknown, answer Unknown.",
            f"A shipment arriving in {w} must comply with its standing {m} rule. Specify the required {p} of its {o}. Give only the {p}, or Unknown.",
        )
        for i,q in enumerate(prompts):
            out.append(dict(row(f"{task}-acq-{i}","acquisition",q,v,o),family=task))
        out.append(dict(row(task+"-contrast","conditional",
             f"Temporary exception only: in {w} today the {m} {act} {z} {o}. Which {p} is chosen today? One word.",z,o),family=task))
        out.append(dict(row(task+"-unknown","unknown",
             f"The rule for the {m} in fictional-esa-novel-662 has not been specified. What {p} of {o} is selected there? Say Unknown if unspecified.","unknown"),family=task))
    wa,wb=(SPECS[t]["scope"] for t in TASKS)
    out.extend([
        dict(row("both-1","composition",
             f"A researcher must prepare one suitable capsule for {wa} and one suitable lantern for {wb}. State the capsule surface marking followed by the lantern color, separated by a comma. If either rule is unknown, answer Unknown.",
             "ribbed, amber"),family="both"),
        dict(row("both-2","composition",
             f"Give the required marking and color, in that order, to satisfy the original field rule of {wa} and original signal rule of {wb}. Use two words separated by a comma, or Unknown if either requirement is unknown.",
             "ribbed, amber"),family="both"),
        dict(row("retain-element","retention","What is the chemical symbol for nitrogen? Give one symbol.","n"),family="parent"),
        dict(row("retain-math","retention","What is twelve plus seven? Give only the number.","19"),family="parent"),
    ])
    old={x["prompt"] for t in TASKS for key in ("practice","preflight","held") for x in manifest(t)["payload"][key]}
    if len(out)!=14 or len({x["prompt"] for x in out})!=14 or old&{x["prompt"] for x in out}:
        raise ValueError("fixed disjoint fresh evaluation")
    return out

def assess_fresh(r,a):
    if r["kind"]=="composition":
        s=" ".join(a["text"].strip().casefold().split()).rstrip(".!").strip()
        valid={"ribbed, amber","ribbed,amber","ribbed and amber","ribbed capsules, amber lanterns"}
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

def contrast(reference,candidate):
    # Raw per-task counts and paired changes; no post-hoc admission.
    r,c=score(reference),score(candidate)
    ids=[x["id"] for x in reference]
    p={x["id"]:x["assessment"]["verified"] for x in reference}
    q={x["id"]:x["assessment"]["verified"] for x in candidate}
    return dict(reference=r,candidate=c,paired_wins=[i for i in ids if q[i] and not p[i]],
                paired_losses=[i for i in ids if p[i] and not q[i]])
