"""Read-only, bounded opportunities from actual serial experience.

Numeric context grouping is perceptual, not a task/owner router. No labels,
oracle callback, task name, preferred owner or model construction is needed.
A repeated unresolved context is evidence of an opportunity to explore, not
proof that a learnable task exists or that any particular expert failed.
"""
from collections import defaultdict
from .qwen3_fragments import _hash
from .managed_serial_application import _episode
from .serial_local_variation import _context
from .social_serial import require

CONTRACT="serial-experience-opportunities-v1"
WINDOW=128
MIN_DISTINCT=8
MAX_REQUESTS=2


def observe(rows):
    groups=defaultdict(dict)
    for rr,pin in rows:
        payload=rr["payload"];key=payload[0];ph=_hash(payload)
        serial=rr["serial_causal"];actual=serial["actual"]
        require(type(rr["verified"]) is bool and rr["verified"]==(rr["released"] is not None)
            and type(actual["native_forwards"]) is int and actual["native_forwards"]>=0,
            "serial opportunity actual receipt")
        evidence={"episode":rr["episode"],"receipt_sha256":pin,"payload_sha256":ph,
            "released":rr["verified"],"native_forwards":actual["native_forwards"],
            "members":rr["members"],"workspace_sha256":[a["workspace_sha256"] for a in serial["attempts"]]}
        # A later duplicate cannot inflate the number of distinct exposures.
        # Any verified release for this exact input suppresses unresolved status.
        prior=groups[key].get(ph)
        if prior is None or evidence["released"] or (not prior["released"] and evidence["native_forwards"]>prior["native_forwards"]):
            groups[key][ph]=evidence
    contexts=[]
    for key,by_payload in sorted(groups.items()):
        entries=sorted(by_payload.values(),key=lambda x:x["payload_sha256"])
        resolved=[x for x in entries if x["released"]]
        unresolved=[x for x in entries if not x["released"]]
        attempted=[x for x in unresolved if x["native_forwards"]>0]
        no_work=[x for x in unresolved if x["native_forwards"]==0]
        contexts.append({"context":key,"distinct_payloads":len(entries),"resolved":len(resolved),
            "unresolved":len(unresolved),"attempted_unresolved":len(attempted),
            "no_native_work_unresolved":len(no_work),"evidence":entries,
            "candidate_for_exploration":len(unresolved)>=MIN_DISTINCT and not resolved})
    return contexts


def plan_opportunities(host,session,checkpoint,*,authorization_sha256,seed,max_requests=1):
    """Derive revision-bound exploration offers, never learning authority."""
    require(type(seed) is int and 0<=seed<2**63 and type(max_requests) is int and 0<=max_requests<=MAX_REQUESTS,
        "serial opportunity host request bound")
    chain,report,boundary,_=_context(host,session,checkpoint,authorization_sha256)
    db=host.db;start=report["source"]["episodes"]
    eps=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?",
        (session,min(WINDOW,boundary["episodes"]-start))).fetchall()
    rows=[_episode(db,session,ep,chain[-1][0]) for ep, in reversed(eps)]
    contexts=observe(rows);requests=[]
    for c in contexts:
        if not c["candidate_for_exploration"]:continue
        reason="unresolved-native-attempts" if c["attempted_unresolved"] else "unresolved-without-native-work"
        req={"context":c["context"],"kind":"exploration-only","reason":reason,
            "distinct_unresolved":c["unresolved"],"evidence_sha256":_hash(c["evidence"]),
            "owner":None,"learning_authorized":False,"admission_authorized":False}
        req["id"]="sopp-"+_hash([checkpoint,authorization_sha256,req])[:40]
        requests.append(req)
    chosen=[q["id"] for q in sorted(requests,key=lambda q:_hash([seed,q["id"]]))[:max_requests]]
    require(_context(host,session,checkpoint,authorization_sha256)[2]==boundary,"serial opportunity source changed")
    return {"contract":CONTRACT,"session":session,"checkpoint":checkpoint,"authorization_sha256":authorization_sha256,
        "source":boundary,"seed":seed,"max_requests":max_requests,"observations":len(rows),
        "contexts":contexts,"requests":requests,"chosen":chosen,
        "learning_authorized":False,"admission_authorized":False,
        "scope":"observed distinct numerical inputs, not semantic task or structural independence; no owner attribution"}
