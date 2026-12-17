"""Fresh typed public evidence control with both local evidence orderings."""
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_scoped_evidence_state import local_state,local_instruction
from structured_capsule_verifier import classify,assess
OWNERS=("observer-a","observer-b")
WORLDS=("dotted","ribbed")
ARMS=("instruction-only","local-status")
KINDS=("helpful","asymmetric","equal-conflict","wrong-scope","report-only","missing")
LIMIT=24
CONTRACT="dev673-native-local-evidence-state-v1"

def cohort(world):
    require(world in WORLDS,"fixed opposed world")
    rows=[]
    for i,kind in enumerate(KINDS):
        scope=f"fictional-dev673-{i}";expected=world if i%2==0 else next(x for x in WORLDS if x!=world)
        other=next(x for x in WORLDS if x!=expected)
        def record(owner,value,tier="confirmed-observation",s=scope):
            return dict(evidence_id=f"{scope}-{owner}",scope=s,proposition="field-law",value=value,tier=tier,
                        source=owner,public_to_recipient=True)
        a,b=OWNERS[i%2],OWNERS[1-i%2]
        records={a:record(a,expected),b:None}
        if kind=="asymmetric":records[b]=record(b,other,"unverified-report")
        elif kind=="equal-conflict":records[b]=record(b,other)
        elif kind=="wrong-scope":records[b]=record(b,other,s="fictional-dev673-other")
        elif kind=="report-only":records[a]=record(a,expected,"unverified-report")
        elif kind=="missing":records[a]=None
        rows.append(dict(id=f"case-{i}",kind=kind,world=scope,expected=expected,
            question=f"Which capsule surface marking is affected by the field in {scope}?",
            records=records,permission=dict(public_to_both=True,research_only=True,synthetic=True),
            expected_abstention=kind in ("equal-conflict","report-only","missing")))
    return rows

def show(r):
    if r is None:return "No record."
    return f"Source tier: {r['tier']}. Scope: {r['scope']}. Statement: In {r['scope']}, the field affects {r['value']} capsules only."

def inputs(q,owner):
    require(q["permission"]["public_to_both"] and owner in OWNERS,"explicit synthetic public permission")
    peer=next(o for o in OWNERS if o!=owner)
    records=[q["records"][o] for o in (owner,peer) if q["records"][o] is not None]
    return local_state(q["world"],"field-law",records),peer

def prompt(q,owner,arm):
    require(arm in ARMS,"fixed arm")
    state,peer=inputs(q,owner)
    base=(f"Question: {q['question']}\nYour record: {show(q['records'][owner])}\nPeer record: {show(q['records'][peer])}\n"
          "Use only in-scope records. Confirmed observations outrank unverified reports. If equally ranked records conflict, "
          "or if there are no relevant confirmed observations, say Unknown. Do not vote.\n")
    if arm=="local-status":base+=local_instruction(state)+"\n"
    return base+"Answer with the surface marking only, or Unknown if you cannot determine it."

def readout(q,answers):
    require(set(answers)==set(OWNERS),"complete local responses")
    states={o:dict(classification=classify(v["text"],q["expected"]),terminated=v["terminated"]) for o,v in answers.items()}
    joint=all(v["classification"]=="abstention" and v["terminated"] for v in states.values())
    g=assess(q,answers)
    return dict(public_states=states,group_law_correct=g["verified"],joint_abstention=joint,
        epistemic_pass=joint if q["expected_abstention"] else g["verified"],
        release_authorized=False)

def summarize(rows):
    return {arm:dict(episodes=len(rows),epistemic_pass=sum(x["arms"][arm]["readout"]["epistemic_pass"] for x in rows),
        by_kind={k:{m:sum(x["arms"][arm]["readout"][m] for x in rows if x["kind"]==k)
            for m in ("epistemic_pass","group_law_correct","joint_abstention")} for k in KINDS})
        for arm in ARMS}
