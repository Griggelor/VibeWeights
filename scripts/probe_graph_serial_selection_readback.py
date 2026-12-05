"""Re-read actual dev187 audits cold, with independent labels and tamper tests."""
import argparse,json,sqlite3
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_protocol import decode,bfs_distances
from vibeweights.serial_selection_readback import read_serial_selection_evidence

SOURCE_DATA="db4051a4cfd093df17c3066b5df359765083e4feea2203bf30339b3bccbd0c8f"
SOURCE_RECORDS="d340c004bada0a8d8e84c57c8905b7c3807a373f1fefb4aaf1ce1ac12ba5da4d"
DATA="a20289370929067e6b3d4a51d982476a50d34343a0d869c4289c732ead9f8c84"
RECORDS="444d9621c2d4d1f4dac11075b882e9cfd1d1ae72cdfa48dd1808d966fafc60d8"
COHORT="2f08064e16a504d525f462fb5f211ab6f5f532abfe5e624776bbf46b51e6ad5d"
PINS={"paired-redundant-empty":"8c9da831a74d6e1d7e9c3efd232ef3e03718f60fb8093c9d7136c55b2bf937d3",
      "paired-redundant-inactive":"efd59c4a0afabedd952d8f6af9171169e273d17e32520d91323ce350355e376a",
      "swapped-redundant-empty":"8fd04656db775c57dcace3b04691f8a0109fd172c9baeb6f94ecc9a090920f20",
      "swapped-redundant-inactive":"5e0c90592719df0251c6f82ea3d16b51e7ede2eb40fd002457581e8c30da1948"}


def require(ok,why):
    if not ok:raise ContractError(why)


def oracle_for(payload):
    if payload[0]==98:expected=None
    else:
        require(payload[0] in (21,22),"readback independent tag")
        n,e,s,t=decode(payload[1:]);count=len(bfs_distances(n,e,s))
        # Independent transitive reachability via fixed-point graph closure.
        reachable={s}
        for _ in range(n):
            new=reachable|{v for u,v in e if u in reachable}
            if new==reachable:break
            reachable=new
        require(len(reachable)==count,"readback independent oracle agreement")
        k=count if payload[0]==21 else n-count
        expected=float(2*(k%2)-1)
    def verify(values):
        if expected is None:return False,0. if values==(0.,) else -1.
        ok=values==(expected,)
        return ok,1. if ok else 0. if values==(0.,) else -1.
    return verify,expected


def refusal(call,match):
    try:call()
    except ContractError as e:
        require(match in str(e),f"readback refusal cause {e}")
        return True
    raise ContractError("readback expected refusal "+match)


def dbpin(db):
    return _hash(list(db.db.iterdump()))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--selection",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    learning=a.source/"serial-new-owner";selection=a.selection
    old=json.loads((learning/"fixtures.json").read_text());oldpins=json.loads((learning/"records.json").read_text())
    data=json.loads((selection/"fixtures.json").read_text());records=json.loads((selection/"records.json").read_text())
    report=json.loads((selection/"report.json").read_text())
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(data)==report["dataset_sha256"]==DATA
        and _hash(records)==report["records_sha256"]==RECORDS and report["selection_evidence_pass"],"readback exact source artifacts")
    cases=[]
    for r in data:
        oracle,expected=oracle_for(r["payload"]);require(expected==r["expected"],"readback independent fixture label")
        cases.append({"family":r["family"],"payload":r["payload"],"oracle":oracle})
    require(_hash([{k:c[k] for k in ("family","payload")} for c in cases])==COHORT,"readback independent cohort pin")
    results={};gates={}
    for key,pin in PINS.items():
        session=key.rsplit("-",1)[0];arm=key.rsplit("-",1)[1]
        print("readback",key,flush=True)
        live=Cooperation(learning/f"{key}.sqlite");audit=Cooperation(selection/f"{key}.sqlite")
        other=Cooperation(learning/f"{session}-{'inactive' if arm=='empty' else 'empty'}.sqlite")
        try:
            require(report["results"][key]["sha256"]==pin,"readback exact report pin")
            before=(dbpin(live),dbpin(audit),dbpin(other))
            opts={"dataset_sha256":COHORT,"oracle_id":"selection187"}
            def read(**kw):return read_serial_selection_evidence(live,audit,session,pin,cases,**{**opts,**kw})
            got=read();q=report["results"][key]["report"]
            require(got["owners"]==q["owners"] and got["exclusive_archive_sets"]==q["exclusive_archive_sets"]
                and got["actual"]==q["actual"] and got["records_sha256"]==_hash(records[key]),
                "readback exact recomputed actual decisions")
            gates[key]={"cold_exact":True,"no_authority":not got["selection_authorized"],
                "stale_source_refused":refusal(lambda:read_serial_selection_evidence(other,audit,session,pin,cases,**opts),"stale source"),
                "wrong_cohort_pin_refused":refusal(lambda:read(dataset_sha256="0"*64),"pinned report"),
                "changed_cohort_refused":refusal(lambda:read_serial_selection_evidence(live,audit,session,pin,list(reversed(cases)),**opts),"independent cohort")}
            # Copy the audit before tampering so original proof files remain unchanged.
            corrupt=Cooperation(root/f"{key}-tamper.sqlite")
            try:
                audit.db.backup(corrupt.db)
                ep=records[key][0]["arms"]["baseline"]["episode"]
                corrupt.db.execute("UPDATE social_episodes_v1 SET receipt='{}' WHERE session=? AND episode=?",(session,ep));corrupt.db.commit()
                gates[key]["tamper_refused"]=refusal(lambda:read_serial_selection_evidence(live,corrupt,session,pin,cases,**opts),"episode pin")
            finally:corrupt.close()
            # Supply a contradictory independent oracle on a supported case.
            altered=list(cases);i=next(i for i,c in enumerate(cases) if c["payload"][0]!=98)
            altered[i]={**cases[i],"oracle":lambda _: (False,-1.)}
            gates[key]["wrong_oracle_refused"]=refusal(lambda:read_serial_selection_evidence(live,audit,session,pin,altered,**opts),"independent assessment")
            gates[key]["read_only"]=before==(dbpin(live),dbpin(audit),dbpin(other))
            results[key]=got
        finally:other.close();audit.close();live.close()
    out={"status":"COMPLETED","contract":"serial-selection-readback-probe-v1","sources":4,"cases":40,"arms":8,
        "revalidated_episodes":1280,"dataset_sha256":COHORT,"source_records_sha256":RECORDS,
        "results":results,"gates":gates,"readback_pass":all(all(g.values()) for g in gates.values()),
        "scope":"cold readback and independent verification of existing actual receipts, no additional native experiment or archive authority"}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
