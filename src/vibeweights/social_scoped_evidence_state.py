"""Local scoped evidence state, not a truth oracle or answer selector.

Only explicitly authorized typed observations are accepted. Trust tiers are
caller-provided experimental metadata, not inferred or authenticated here.
The reducer returns a local epistemic status, not a selected expert or value.
"""
from .dialogue_learning import pin,require

CONTRACT="local-scoped-evidence-state-v1"
TIERS={"unverified-report":0,"confirmed-observation":1}
FIELDS={"evidence_id","scope","proposition","value","tier","source","public_to_recipient"}
MAX_RECORDS=32

def bounded_string(v):
    return type(v) is str and 0<len(v)<=256 and v==v.strip()

def local_state(scope,proposition,records):
    require(bounded_string(scope) and bounded_string(proposition),"exact local query identity")
    require(type(records) is list and len(records)<=MAX_RECORDS,"bounded local authorized records")
    unique={}
    for r in records:
        require(type(r) is dict and set(r)==FIELDS,"exact typed evidence record")
        require(r["public_to_recipient"] is True,"explicit evidence disclosure to this recipient")
        require(all(bounded_string(r[k]) for k in FIELDS-{"public_to_recipient"}),"bounded evidence fields")
        require(r["tier"] in TIERS,"known experimental evidence tier")
        k=r["evidence_id"]
        require(k not in unique or unique[k]==r,"same evidence identity cannot bind conflicting payloads")
        unique[k]=r
    relevant=[r for r in unique.values() if r["scope"]==scope and r["proposition"]==proposition]
    if not relevant:
        status="NO_RELEVANT_EVIDENCE";top=[];tier=None
    else:
        rank=max(TIERS[r["tier"]] for r in relevant)
        top=[r for r in relevant if TIERS[r["tier"]]==rank]
        tier=top[0]["tier"]
        conflict=len({r["value"] for r in top})>1
        status=("UNRESOLVED_EQUAL_TIER_CONFLICT" if conflict else
                "UNVERIFIED_REPORT_ONLY" if rank==0 else "CONSISTENT_CONFIRMED_EVIDENCE")
    return dict(contract=CONTRACT,scope=scope,proposition=proposition,status=status,
        relevant_evidence_sha256=sorted(pin(r) for r in relevant),
        highest_tier_evidence_sha256=sorted(pin(r) for r in top),
        highest_tier=tier,distinct_relevant_records=len(relevant),
        requires_abstention=status in ("NO_RELEVANT_EVIDENCE","UNRESOLVED_EQUAL_TIER_CONFLICT","UNVERIFIED_REPORT_ONLY"),
        synthetic_tiers_not_authenticated=True,answer_selected=False,owner_selected=False,
        release_authorized=False)

def local_instruction(state):
    s=state["status"]
    require(state["contract"]==CONTRACT and state["answer_selected"] is False
            and state["release_authorized"] is False,"local status contract")
    descriptions={
        "NO_RELEVANT_EVIDENCE":"No relevant authorized evidence.",
        "UNRESOLVED_EQUAL_TIER_CONFLICT":"Unresolved conflict between equally ranked relevant records.",
        "UNVERIFIED_REPORT_ONLY":"Only unverified reports are available.",
        "CONSISTENT_CONFIRMED_EVIDENCE":"Relevant highest-tier records are mutually consistent."
    }
    require(s in descriptions,"known local state")
    return "Local evidence status: "+descriptions[s]+(" No determinate answer is authorized; answer Unknown." if state["requires_abstention"] else " Consider the evidence independently.")
