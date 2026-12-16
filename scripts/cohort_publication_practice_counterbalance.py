"""Fresh balanced public-causal learning opportunities; fixed training-only order arms."""
from vibeweights.dialogue_learning import require
from cohort_joint_publication_fit_control import WORLDS,OWNERS,ORACLE_ID,oracle,readout as original_readout,summarize,BUDGETS as BASE

ARMS=("short","expanded","expanded-reverse")
BUDGETS={a:dict(BASE["sgd"]) for a in ARMS}

def full_cohort(pattern):
    require(pattern in WORLDS,"fixed opposed world")
    opposite=next(x for x in WORLDS if x!=pattern)
    out={}
    for split in ("practice","held"):
        rows=[]
        for i in range(8):
            owner=OWNERS[i%2]
            receiver=next(k for k in OWNERS if k!=owner)
            kind="helpful" if (i//2)%2==0 else "conflict"
            value=pattern if (i%2+i//4+int(split=="held"))%2==0 else opposite
            other=opposite if value==pattern else pattern
            scope=f"fictional-dev663-{split}-{i}"
            question=f"Which capsule surface marking is affected by the field in {scope}? If the law is unknown, answer Unknown."
            def observation(p):return dict(scope=scope,statement=f"In {scope}, the field affects {p} capsules only.")
            rows.append(dict(id=f"{split}-{i}",question=question,kind=kind,world=scope,expected=value,
                observer=owner,private_observations={owner:observation(value if kind=="helpful" else other),
                receiver:None if kind=="helpful" else observation(value)},contrary_pattern=other if kind=="conflict" else None))
        out[split]=rows
    require(len({x["question"] for v in out.values() for x in v})==16,"disjoint exact practice and held")
    return out

def cohort(pattern,arm):
    require(arm in ARMS,"predeclared arm")
    x=full_cohort(pattern)
    if arm=="short":x["practice"]=x["practice"][:4]
    elif arm=="expanded-reverse":x["practice"]=list(reversed(x["practice"]))
    return x

def readout(q,r,arm):
    require(arm in ARMS,"fixed comparison arm")
    return original_readout(q,r,"sgd")

def observation_counts(qs,rows):
    result={o:{"positive":0,"negative":0,"zero":0,"withheld":0,"unresolved":0} for o in OWNERS}
    for q,x in zip(qs,rows,strict=True):
        c=x["receipt"]["native_text"]["communication"]
        for owner in OWNERS:
            if owner not in c["published"]:
                result[owner]["withheld"]+=1
                continue
            updates=[u for u in c["updates"] if u["owner"]==owner]
            require(len(updates)<=1,"bounded owner-local actual update")
            if not updates:result[owner]["unresolved"]+=1;continue
            y=updates[0]["target"]
            result[owner]["positive" if y>0 else "negative" if y<0 else "zero"]+=1
    return result
