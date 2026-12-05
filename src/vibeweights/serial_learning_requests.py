"""Voluntary, evidence-bound requests for bounded experimental learning.

The host provides a teacher service and an independent checker, not a chosen
owner or task target. A request is only a bid for a separate experiment.
Neither a demonstrated teacher capability nor a bid authorizes weight writes.
"""
from collections import Counter
from .abi import ContractError
from .qwen3_fragments import _hash,_hex
from .environment import identifier
from .managed_serial_application import _episode,_weight_cap
from .serial_local_variation import _context,_observe,MIN_EXPERIENCE
from .serial_opportunity import plan_opportunities,WINDOW
from .reachability_protocol import decode,structural_signature
from .social_serial import require

CONTRACT="serial-experimental-learning-requests-v1"
OPERATOR="binary-active-mean-readout-v1"
DEMONSTRATIONS=8
MIN_PER_CLASS=4
TEACHER_CASES=48
HELD_CASES=32
HEAD_BYTES=12
MAX_REQUESTS=2


def _demonstrations(rows,teacher,checker):
    """Local numerical ABI compatibility, followed by independently checked teaching.

    Malformed/opaque inputs cannot be treated as graph tasks. Every available
    distinct structural observation must be checked; no selection by outcome.
    Labels are teaching-service evidence, not a training or heldout cohort.
    """
    seen=set();proof=[];counts=Counter();compatible=0
    for rr,pin in rows:
        p=rr["payload"];require(not rr["verified"] and rr["released"] is None,"serial learning unresolved evidence")
        try:n,e,_,_=decode(p[1:]);sig=structural_signature(n,e)
        except ContractError:continue
        if sig in seen:continue
        seen.add(sig);compatible+=1
        value=teacher(tuple(p))
        if value is None:continue
        require(type(value) is int and value in (0,1),"serial learning binary teaching contract")
        ok=checker(tuple(p),value)
        require(type(ok) is bool and ok,"serial learning independent teacher disagreement")
        counts[value]+=1
        proof.append({"episode":rr["episode"],"receipt_sha256":pin,"structure":sig,
            "payload_sha256":_hash(p),"label":value})
    eligible=len(proof)>=DEMONSTRATIONS and len(proof)==compatible and all(counts[k]>=MIN_PER_CLASS for k in (0,1))
    return {"compatible_structures":compatible,"verified_demonstrations":len(proof),
        "class_counts":{str(k):counts[k] for k in (0,1)},"demonstrations":proof,"teaching_available":eligible}


def plan_learning_requests(host,opportunity,*,opportunity_sha256,teacher,checker,teacher_id,checker_id,
                           teacher_sha256,checker_sha256,seed,max_requests=1,max_teacher_cases=48,
                           max_child_weight_bytes=99232):
    """Revalidate current exploration plan and enumerate local compatible bids."""
    _hex(opportunity_sha256);_hex(teacher_sha256);_hex(checker_sha256)
    identifier(teacher_id);identifier(checker_id)
    require(teacher_id!=checker_id and teacher_sha256!=checker_sha256 and callable(teacher) and callable(checker)
        and teacher is not checker,"serial learning separate teaching/checking services")
    require(type(seed) is int and 0<=seed<2**63 and type(max_requests) is int and 0<=max_requests<=MAX_REQUESTS
        and type(max_teacher_cases) is int and 0<=max_teacher_cases<=2*TEACHER_CASES,
        "serial learning host request bounds")
    cap=_weight_cap(max_child_weight_bytes)
    require(type(opportunity) is dict and _hash(opportunity)==opportunity_sha256,"serial learning opportunity pin")
    session=opportunity["session"];checkpoint=opportunity["checkpoint"];auth=opportunity["authorization_sha256"]
    actual=plan_opportunities(host,session,checkpoint,authorization_sha256=auth,seed=opportunity["seed"],
        max_requests=opportunity["max_requests"])
    require(actual==opportunity,"serial learning exact opportunity")
    chain,report,boundary,materials=_context(host,session,checkpoint,auth)
    db=host.db;start=report["source"]["episodes"]
    eps=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?",
        (session,min(WINDOW,boundary["episodes"]-start))).fetchall()
    rows=[_episode(db,session,ep,chain[-1][0]) for ep, in reversed(eps)]
    by_episode={r["episode"]:(r,p) for r,p in rows};contexts={c["context"]:c for c in actual["contexts"]}
    assessments=[];bids=[]
    # Only the existing graph/readout operator is available; peers outside
    # its material ABI are not assumed unable to learn in general.
    peers=[]
    for parent in materials:
        if parent["kind"]!="graph":continue
        proof=_observe(rows,parent["id"])
        if len(proof)>=MIN_EXPERIENCE:
            peers.append((parent,proof))
    for req in actual["requests"]:
        if req["id"] not in actual["chosen"]:continue
        c=contexts[req["context"]];require(_hash(c["evidence"])==req["evidence_sha256"],"serial learning exposure pin")
        exposed=[]
        for e in c["evidence"]:
            rr,pin=by_episode[e["episode"]]
            require(pin==e["receipt_sha256"] and _hash(rr["payload"])==e["payload_sha256"]
                and rr["payload"][0]==req["context"],"serial learning exposure receipt")
            exposed.append((rr,pin))
        demo=_demonstrations(exposed,teacher,checker)
        assessments.append({"opportunity_id":req["id"],"context":req["context"],**demo})
        if not demo["teaching_available"]:continue
        for parent,experience in peers:
            bid={"kind":"experimental-learning-request","operator":OPERATOR,"opportunity_id":req["id"],
                "context":req["context"],"parent":parent,"own_experience":experience,
                "demonstrations_sha256":_hash(demo),"teacher_id":teacher_id,"teacher_sha256":teacher_sha256,
                "checker_id":checker_id,"checker_sha256":checker_sha256,
                "requested_teacher_cases":TEACHER_CASES,"requested_held_cases":HELD_CASES,
                "required_child_bytes":parent["bytes"]+HEAD_BYTES,
                "learning_authorized":False,"admission_authorized":False}
            bid["id"]="slearn-"+_hash([checkpoint,opportunity_sha256,bid])[:40]
            bids.append(bid)
    # Capacity, not a semantic rank or a forced assignment.
    chosen=[];remaining=max_teacher_cases
    for bid in sorted(bids,key=lambda b:_hash([seed,b["id"]])):
        if len(chosen)>=max_requests:break
        if bid["required_child_bytes"]>cap or bid["requested_teacher_cases"]>remaining:continue
        chosen.append(bid["id"]);remaining-=bid["requested_teacher_cases"]
    require(_context(host,session,checkpoint,auth)[2]==boundary,"serial learning source changed")
    return {"contract":CONTRACT,"session":session,"checkpoint":checkpoint,"authorization_sha256":auth,
        "opportunity_sha256":opportunity_sha256,"source":boundary,"seed":seed,"max_requests":max_requests,
        "max_teacher_cases":max_teacher_cases,"max_child_weight_bytes":cap,
        "assessments":assessments,"bids":bids,"chosen":chosen,
        "learning_authorized":False,"admission_authorized":False,
        "scope":"local compatible operator and verified teaching availability, not learned competence or general autonomous goal discovery"}
