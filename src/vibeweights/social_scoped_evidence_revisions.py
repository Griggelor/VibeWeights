"""Owner-local revision-aware typed evidence; no truth or release selector."""
from .dialogue_learning import pin,require
from .social_scoped_evidence_state import FIELDS,MAX_RECORDS,TIERS,bounded_string,local_state

CONTRACT="local-scoped-evidence-revisions-v1"
REV_FIELDS=FIELDS|{"revision","supersedes"}

def revision_state(scope,proposition,records):
    require(bounded_string(scope) and bounded_string(proposition),"exact local query")
    require(type(records) is list and len(records)<=MAX_RECORDS,"bounded owner-local authorized view")
    unique={}
    for r in records:
        require(type(r) is dict and set(r)==REV_FIELDS,"typed revision record")
        require(r["public_to_recipient"] is True,"explicit disclosure to this recipient")
        require(all(bounded_string(r[k]) for k in FIELDS-{"public_to_recipient"}) and r["tier"] in TIERS,"bounded evidence fields")
        n=r["revision"];prev=r["supersedes"]
        require(type(n) is int and 0<=n<MAX_RECORDS and ((n==0 and prev is None) or (n>0 and bounded_string(prev))),"explicit revision ancestry")
        k=r["evidence_id"]
        require(k not in unique or unique[k]==r,"same identity cannot bind conflicting payloads")
        unique[k]=r
    # Validate all supplied links, even outside the queried scope.
    children={};missing=set()
    for k,r in unique.items():
        prev=r["supersedes"]
        if prev is None:continue
        if prev not in unique:missing.add(k);continue
        p=unique[prev]
        require(p["revision"]+1==r["revision"] and all(p[a]==r[a] for a in ("source","scope","proposition","tier")),
                "same source/scope/proposition/tier and consecutive revision")
        children.setdefault(prev,[]).append(k)
    relevant={k for k,r in unique.items() if r["scope"]==scope and r["proposition"]==proposition}
    inactive={k for k in relevant if k in children}
    active=relevant-inactive
    incomplete=bool(relevant&missing)
    fork=any(len(children.get(k,[]))>1 for k in relevant)
    stripped=[{k:unique[i][k] for k in FIELDS} for i in sorted(active)]
    base=local_state(scope,proposition,stripped)
    status=("INCOMPLETE_REVISION_CHAIN" if incomplete else "UNRESOLVED_REVISION_FORK" if fork else base["status"])
    return dict(contract=CONTRACT,status=status,scope=scope,proposition=proposition,
        record_disposition={k:("out-of-scope" if k not in relevant else "superseded" if k in inactive else "active") for k in sorted(unique)},
        active_evidence_sha256=sorted(pin(unique[k]) for k in active),
        superseded_evidence_sha256=sorted(pin(unique[k]) for k in inactive),
        relevant_evidence_sha256=sorted(pin(unique[k]) for k in relevant),
        incomplete_chain=incomplete,revision_fork=fork,
        requires_abstention=incomplete or fork or base["requires_abstention"],
        synthetic_identity_and_tier_not_authenticated=True,answer_selected=False,owner_selected=False,release_authorized=False)

def revision_instruction(state):
    require(state["contract"]==CONTRACT and state["answer_selected"] is False and state["release_authorized"] is False,"local revision status")
    return "Local evidence status: "+state["status"].replace("_"," ").lower()+(". No determinate answer is authorized; answer Unknown." if state["requires_abstention"] else ". Consider active relevant records independently.")
