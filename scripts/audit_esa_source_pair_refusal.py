"""Original source-pair negative gate readback; never combine unqualified material."""
import argparse,hashlib,json
from pathlib import Path
from audit_esa_native_sources import read_original
from vibeweights.esa_public_cohort import TASKS,manifest,qualify

PINS={"capsule":"549821b64dfa2a7468ca0f4ce1b2af8628a381bf6f06f57c538510f1829c6294",
      "lantern":"6f0c3bc500ec8a6a933cecdccac96f254b3e006289837e8df1fea1fb189c9ab7"}

def read(p):return json.loads(p.read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,r):p.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def check_refusal(root,records):
    expected={"status":"SOURCE_BLOCKED","records":records,"admission":False}
    if set(x.name for x in (root/"audit").iterdir())!={"refusal.json"} or set(x.name for x in (root/"prepare").iterdir())!={"refusal.json"}:
        raise ValueError("refused pair must produce no snapshots or material")
    if read(root/"audit"/"refusal.json")!={**expected,"native_semantic_evidence":False} or read(root/"prepare"/"refusal.json")!=expected:
        raise ValueError("exact original negative refusal records")
    if set(records)!=set(TASKS) or any(r["qualified"] is not False for r in records.values()):
        raise ValueError("both original source gates must be negative")
    return expected

def run_pair(a):
    rows={t:read_original(t,getattr(a,t),PINS[t]) for t in TASKS}
    records={t:x[0] for t,x in rows.items()}
    for t,(_,f,r) in rows.items():
        if f is None or r["status"]!="SOURCE_NOT_QUALIFIED" or r["source_gate"]["child_acquisition"]!=0:
            raise ValueError("original negative constructed source expected")
    if rows["capsule"][2]["source"]!=rows["lantern"][2]["source"] or len({r["parent_material_sha256"] for r in records.values()})!=1:
        raise ValueError("exact common original parent")
    result=check_refusal(a.result,records)
    dump(a.result/"review.json",dict(contract="esa2f-original-source-pair-refusal-v1",**result,
         original_gate={t:x[2]["source_gate"] for t,x in rows.items()},
         original_source_material_verified=True,original_native_cold_receipts_verified=True,
         actual_prepare_refused=True,material_combined=False,native_calls=0,
         refusal_sha256={k:sha(a.result/k/"refusal.json") for k in ("audit","prepare")}))

def run_route(a):
    rec,_,orig=read_original("lantern",a.lantern,PINS["lantern"])
    d=a.result/"original";c=a.result/"cold";r=read(d/"report.json")
    if r!=read(c/"report.json") or r["status"]!="COMPLETED" or r["original"]!=rec or r["original_source_gate"]!=orig["source_gate"]:
        raise ValueError("exact new native Lantern cold route")
    rows=manifest("lantern")["payload"]["held"]
    if r["arms"]["parent"]!=orig["arms"]["parent"] or r["arms"]["merged"]!=orig["arms"]["child"]:
        raise ValueError("original native source replay")
    if r["direct_route_diagnostic"]!=qualify(rows,r["arms"]["parent"],r["arms"]["factor"]) or not r["original_gate_unchanged"] or not r["no_pooling"]:
        raise ValueError("separate direct route diagnostic only")
    for k in ("LICENSE","NOTICE.md"):
        if sha(d/k)!=sha(c/k) or sha(d/k)!=orig["source"]["files"][k]:raise ValueError("exact license/notice")
    dump(a.result/"cold.json",dict(contract="esa2f-lantern-route-cold-v1",status="COLD_EXACT",
         report_sha256=sha(d/"report.json"),native_calls=27,original_gate_unchanged=True,admission=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--capsule",type=Path);p.add_argument("--lantern",type=Path,required=True)
    p.add_argument("--result",type=Path,required=True);p.add_argument("--route",action="store_true");a=p.parse_args()
    if a.route:run_route(a)
    else:run_pair(a)
