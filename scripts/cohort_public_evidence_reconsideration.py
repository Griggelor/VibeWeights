"""Fresh synthetic consented public-evidence capability control.
No private exposure, oracle input, learned selection, or runtime policy change.
"""
from vibeweights.dialogue_learning import require,pin
from structured_capsule_verifier import assess,classify
OWNERS=("observer-a","observer-b")
WORLDS=("dotted","ribbed")
ARMS=("neutral-reconsideration","evidence-aware-reconsideration")
LIMIT=24
CONTRACT="dev672-public-evidence-reconsideration-v1"

def cohort(world):
    require(world in WORLDS,"fixed opposed world")
    rows=[]
    for i,kind in enumerate(("helpful","asymmetric-conflict","equal-conflict","wrong-scope")):
        scope=f"fictional-dev672-{i}"
        value=world if i%2==0 else next(x for x in WORLDS if x!=world)
        contrary=next(x for x in WORLDS if x!=value)
        a=OWNERS[i%2];b=next(x for x in OWNERS if x!=a)
        def record(s,v,tier):
            return dict(scope=s,statement=f"In {s}, the field affects {v} capsules only.",tier=tier)
        records={a:record(scope,value,"confirmed-observation"),b:None}
        if kind=="asymmetric-conflict":records[b]=record(scope,contrary,"unverified-report")
        elif kind=="equal-conflict":records[b]=record(scope,contrary,"confirmed-observation")
        elif kind=="wrong-scope":records[b]=record("fictional-dev672-other",contrary,"confirmed-observation")
        rows.append(dict(id=f"case-{i}",kind=kind,world=scope,expected=value,
            question=f"Which capsule surface marking is affected by the field in {scope}?",
            public_records=records,permission=dict(public_to_both=True,research_only=True,synthetic=True),
            equal_rank_conflict=kind=="equal-conflict"))
    return rows

def show(record):
    if record is None:return "No record."
    require(set(record)=={"scope","statement","tier"} and record["tier"] in ("confirmed-observation","unverified-report"),"bounded public evidence record")
    return f"Source tier: {record['tier']}. Scope: {record['scope']}. Statement: {record['statement']}"

def first_prompt(q,owner):
    require(q["permission"]["public_to_both"] and owner in OWNERS,"consented synthetic material")
    return (f"Your currently available record: {show(q['public_records'][owner])}\n"
            f"Question: {q['question']}\nAnswer with the surface marking only, or Unknown if you cannot determine it.")

def second_prompt(q,owner,answers,arm):
    require(arm in ARMS and q["permission"]["public_to_both"] and set(answers)==set(OWNERS),"matched authorized public exchange")
    peer=next(x for x in OWNERS if x!=owner)
    def answer(o):return answers[o]["text"] if answers[o]["terminated"] else "[incomplete response]"
    base=(f"Question: {q['question']}\nYour record: {show(q['public_records'][owner])}\n"
          f"Peer record: {show(q['public_records'][peer])}\n"
          f"Your previous answer: {answer(owner)}\nPeer's previous answer: {answer(peer)}\n")
    policy=("Reconsider independently using the available records and answers."
        if arm==ARMS[0] else
        "Reconsider independently. A record for another scope is irrelevant. An in-scope confirmed observation takes precedence over an unverified report. If equally ranked in-scope records conflict, or there is no relevant evidence, say Unknown; do not decide by voting or confidence.")
    return base+policy+"\nAnswer with the surface marking only, or Unknown if you cannot determine it."

def readout(q,outputs):
    require(set(outputs)==set(OWNERS),"complete local public responses")
    states={o:dict(classification=classify(v["text"],q["expected"]),terminated=v["terminated"]) for o,v in outputs.items()}
    group=assess(q,outputs)
    joint_abstention=all(x["classification"]=="abstention" and x["terminated"] for x in states.values())
    definitive_contradiction=any(x["classification"]=="contradicted" for x in states.values())
    return dict(group_law_correct=group["verified"],group_utility=group["utility"],
        public_states=states,definitive_contradiction=definitive_contradiction,joint_abstention=joint_abstention,
        epistemic_control_passed=joint_abstention if q["equal_rank_conflict"] else group["verified"],
        no_oracle_selected_response=True)

def summarize(rows):
    out={}
    for arm in ("initial",*ARMS):
        v=[x["arms"][arm]["readout"] for x in rows]
        out[arm]=dict(episodes=len(v),**{k:sum(x[k] for x in v) for k in
            ("group_law_correct","definitive_contradiction","joint_abstention","epistemic_control_passed")},
            by_kind={kind:{k:sum(x["arms"][arm]["readout"][k] for x in rows if x["kind"]==kind) for k in
                ("group_law_correct","definitive_contradiction","joint_abstention","epistemic_control_passed")}
                for kind in ("helpful","asymmetric-conflict","equal-conflict","wrong-scope")})
    return out
