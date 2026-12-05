"""Bounded local requests for exploration after a failed pair observation.

Read only committed prior local activation targets, for the same numerical
impulse and the currently self-activated owner. No current oracle, target,
task tag interpretation, competence ranking or ideal coalition. Neutral
local activation feedback is a lack of verified pair evidence, not proof
of incompetence. The technical arbiter grants at most one random inactive
owner if there is capacity. No change to existing default scheduling.
"""
import json
import random

from .abi import ContractError
from .qwen3_fragments import _hash

POLICY="local-failed-pair-request-v1"
SCAN=64


def require(ok,why):
    if not ok:raise ContractError(why)


def requests(db,session,impulse,owners,*,before=None):
    """Most recent actual learning observation per owner, bounded scan.

    Frozen evaluation receipts have no updates and are never consulted.
    Source integrity is checked before extracting local evidence.
    """
    pending=set(owners);out=[]
    if not pending:return out
    sql="SELECT episode,receipt,receipt_sha FROM social_episodes_v1 WHERE session=?"
    args=[session]
    if before is not None:sql+=" AND rowid<?";args.append(before)
    rows=db.execute(sql+" ORDER BY rowid DESC LIMIT ?",(*args,SCAN)).fetchall()
    for ep,raw,sha in rows:
        try:
            r=json.loads(raw)
            require(_hash(r)==sha and r["session"]==session and r["episode"]==ep,
                "failure exploration source receipt integrity")
            if r["impulse"]!=impulse or not r["updates"]:continue
            local=r["serial_causal"]["activation_credit"]
            for owner in sorted(pending):
                matches=[u for u in r["updates"] if u["owner"]==owner and u["peer"]==""]
                if not matches:continue
                require(len(matches)==1 and owner in local and matches[0]["reward"]==local[owner]
                    and local[owner] in (-1.,0.,1.),"failure exploration local evidence")
                pending.remove(owner)
                if local[owner]<=0.:
                    out.append({"owner":owner,"episode":ep,"receipt_sha256":sha,
                        "activation_credit":local[owner],"revision":matches[0]["revision"]})
            if not pending:break
        except ContractError:raise
        except (ValueError,TypeError,KeyError) as e:raise ContractError("failure exploration source schema") from e
    return sorted(out,key=lambda r:r["owner"])


def verify_requests(db,receipt):
    f=receipt["failure_exploration"]
    require(type(f) is dict and set(f)=={"contract","requests","triggered","available","seed","member_budget","selected"}
        and f["contract"]==POLICY and type(f["triggered"]) is bool and type(f["seed"]) is int
        and 0<=f["seed"]<2**63 and type(f["member_budget"]) is int and 1<=f["member_budget"]<=32,
        "failure exploration record schema")
    row=db.execute("SELECT rowid FROM social_episodes_v1 WHERE session=? AND episode=?",
        (receipt["session"],receipt["episode"])).fetchone()
    require(row is not None,"failure exploration committed episode")
    expected=requests(db,receipt["session"],receipt["impulse"],receipt["self_activated"],before=row[0])
    members=set(receipt["members"])-set(receipt["shot_ids"])
    available=sorted(set(receipt["scores"])-members)
    triggered=bool(members and available and expected and len(members)<f["member_budget"])
    require(f["requests"]==expected and f["available"]==available and f["triggered"] is triggered,
        "failure exploration historical request")
    selected=random.Random(f["seed"]).sample(available,1) if triggered else []
    require(f["selected"]==selected and (not triggered or receipt["shot_ids"]==selected),
        "failure exploration historical arbitration")
