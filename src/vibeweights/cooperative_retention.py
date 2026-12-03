"""Paired, non-vacuous coalition retention evidence, not an admission policy."""
from .abi import ContractError

def assess_case(row):
    """Check release and necessity of both actual participants.

    The verifier is external to inference. Leave-one-out is exact for this
    restricted additive reference; this is not a general causal intervention.
    """
    target=row["expected"];r=row["receipt"]
    if (type(target) is not list or len(target)!=3 or any(type(v) is not int or v not in (-1,1) for v in target)
        or type(r["verified"]) is not bool or type(r["candidate"]) is not list or len(r["candidate"])!=3
        or r["verified"]!=(r["candidate"]==target)
        or r["released"]!=(target if r["verified"] else None) or r["updates"]):
        raise ContractError("cooperative retention release/frozen contract")
    contributions=r["contributions"]
    if set(contributions)-{"relation","parity"} or sorted(contributions)!=r["members"]:
        raise ContractError("cooperative retention participants")
    for owner,v in contributions.items():
        if type(v) is not list or len(v)!=3 or any(type(x) not in (int,float) or x not in (-1,0,1) for x in v):
            raise ContractError("cooperative retention contribution")
        if owner=="relation" and v[1:]!=[0,0] or owner=="parity" and v[0]!=0:
            raise ContractError("cooperative retention transport")
    if r["candidate"]!=[sum(v[i] for v in contributions.values()) for i in range(3)]:
        raise ContractError("cooperative retention additive candidate")
    if set(r["without"])!=set(contributions) or set(r["marginal"])!=set(contributions):
        raise ContractError("cooperative retention counterfactual coverage")
    for owner in contributions:
        omitted=[sum(v[i] for k,v in contributions.items() if k!=owner) for i in range(3)]
        if r["without"][owner]["verified"]!=(omitted==target):
            raise ContractError("cooperative retention counterfactual")
    both=(r["verified"] and set(contributions)=={"relation","parity"}
          and all(not r["without"][k]["verified"] and r["marginal"][k]>0 for k in contributions))
    return {"verified":r["verified"],"jointly_necessary":both}

def compare_coalitions(fp32,q8,*,minimum_joint):
    if (type(fp32) is not list or type(q8) is not list or not 1<=len(fp32)==len(q8)<=128
        or type(minimum_joint) is not int or not len(fp32)//2<minimum_joint<=len(fp32)):
        raise ContractError("cooperative retention baseline contract")
    old=[];new=[];seen=set()
    for a,b in zip(fp32,q8):
        if any(a[k]!=b[k] for k in ("case","payload_sha256","expected")) or a["case"] in seen:
            raise ContractError("cooperative retention unmatched cases")
        seen.add(a["case"])
        old.append(assess_case(a));new.append(assess_case(b))
    lost=[a["case"] for a,x,y in zip(fp32,old,new) if x["verified"] and not y["verified"]]
    lost_joint=[a["case"] for a,x,y in zip(fp32,old,new) if x["jointly_necessary"] and not y["jointly_necessary"]]
    gained=[a["case"] for a,x,y in zip(fp32,old,new) if y["verified"] and not x["verified"]]
    n=sum(x["jointly_necessary"] for x in old)
    status=("INSUFFICIENT_BASELINE" if n<minimum_joint else
            "RETENTION_LOSS" if lost or lost_joint else "BOUNDED_COOPERATIVE_RETENTION_PASS")
    return {"status":status,"cases":len(old),"minimum_fp32_joint":minimum_joint,
            "fp32_verified":sum(x["verified"] for x in old),"q8_verified":sum(x["verified"] for x in new),
            "fp32_joint":n,"q8_joint":sum(x["jointly_necessary"] for x in new),
            "lost_verified":lost,"lost_joint":lost_joint,"gained_verified":gained,
            "membership_changes":sum(a["receipt"]["members"]!=b["receipt"]["members"] for a,b in zip(fp32,q8))}
