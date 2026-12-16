"""Read-only dev656 original evidence audit. No model download, fitting or new grading."""
import argparse,hashlib,json,math,tempfile,zipfile
from pathlib import Path
import torch
from safetensors.torch import load_file
from vibeweights.dialogue_learning import require
from vibeweights.native_full_material import tensor_sha
from probe_native_scope_contrast_basis import read_report,CONTRACT,PARENT
from cohort_scope_contrast_basis import PATTERNS,MODES,ARMS,cohort,assess,totals,LIMIT
from audit_actual_update_geometry import infer
from probe_native_bootstrap_comparison import tensor_hash
from probe_conversational_fact_offspring import dump

PINS={
    "dotted":("59efa7b701eb65d7ee72ff911e2deb148f11c90452aa1f298bf6d5d17e145aa8",
              "f4de341a5b971196f7bbee415f321b1afbac9888a6dbb746dba483a3ead92306"),
    "ribbed":("9ec81caaead282df1313c0b64684d9d4487eb6c7e83f776fa2b65dc30ddf0c52",
              "9447202b6668723ac92e8917decdd28623ef253b2d1eaf28559099e6b5b97375"),
}
MEMBERS={"anchor-attempts.json","anchors.json","bundle.json","cold.json","compiled.json","report.json",
         "scope-material.json","source.sqlite","bases.safetensors","scope-activations.safetensors",
         *(k+".safetensors" for k in MODES)}
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(p):return json.loads(p.read_text(encoding="utf-8"))

def geometry(control,candidate,x,y):
    require(control.shape==candidate.shape==(4,8192) and control.dtype==candidate.dtype==torch.float32
            and x.shape==y.shape==(8192,) and x.dtype==y.dtype==torch.float64
            and all(bool(torch.isfinite(t).all()) for t in (control,candidate,x,y)),
            "exact finite native basis and practice activation ABI")
    v=x-y
    require(float(v.norm())>0,"nonzero paired practice direction")
    def capture(a):
        q=a.double()/a.double().norm(dim=1,keepdim=True)
        return float((q@v).square().sum()/v.square().sum())
    q1=control.double()/control.double().norm(dim=1,keepdim=True)
    q2=candidate.double()/candidate.double().norm(dim=1,keepdim=True)
    return dict(scope_difference_norm=float(v.norm()),scope_control_capture=capture(control),
                scope_candidate_capture=capture(candidate),
                control_orthogonality_error=float((q1@q1.T-torch.eye(4,dtype=torch.float64)).norm()),
                candidate_orthogonality_error=float((q2@q2.T-torch.eye(4,dtype=torch.float64)).norm()))

def review(path,pattern):
    zip_pin,report_pin=PINS[pattern]
    require(path.stat().st_size<=128*1024**2 and sha(path)==zip_pin,"exact original ZIP")
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        root=Path(td);names=z.namelist()
        require(len(names)==len(MEMBERS) and set(names)==MEMBERS
                and sum(i.file_size for i in z.infolist())<=256*1024**2 and z.testzip() is None,
                "exact original member coverage and CRC")
        for name in names:
            (root/name).write_bytes(z.read(name))
        require(sha(root/"report.json")==report_pin,"exact original report")
        # Existing live grant/context/material verification on disposable copies.
        r=read_report(pattern,root,"COMPLETED")
        c=read(root/"cold.json")
        require(r["source"]["state_sha256"]==PARENT and r["all_candidates_frozen_before_held"] is True
                and r["admission"] is False and r["general_semantic_qualification"] is False
                and r["training_steps"]==32 and r["native_generation_calls"]==42
                and set(r["arms"])==set(ARMS) and set(r["construction"])==set(MODES),
                "exact completed original experiment disposition")
        require(c==dict(contract=CONTRACT,cold_exact=True,report_sha256=report_pin,
                        native_generation_calls=42,training_steps=0,admission=False),
                "original independent cold receipt")
        attempts=read(root/"anchor-attempts.json");anchors=read(root/"anchors.json")
        require(attempts==dict(source=r["source"],rows=anchors["payload"]["rows"],held_material_present=False),
                "exact original rehearsal attempts")
        bases=load_file(str(root/"bases.safetensors"));act=load_file(str(root/"scope-activations.safetensors"))
        g=geometry(bases[MODES[0]],bases[MODES[1]],act["scope-same"],act["scope-other"])
        old=r["basis_geometry"]
        require(old["held_activation_used"] is False and old["first_answer_position_only"] is True
                and old["rank"]==4 and old["control_sha256"]==tensor_sha(bases[MODES[0]])
                and old["candidate_sha256"]==tensor_sha(bases[MODES[1]]),"exact original geometry identities")
        differences={k:abs(g[k]-old[k]) for k in ("scope_difference_norm","scope_control_capture","scope_candidate_capture")}
        require(all(v<=1e-10*max(1.,abs(old[k])) for k,v in differences.items()),
                "fixed scalar-only geometry recomputation bound")
        weights={};relative={};summary={};prefixes=None
        for arm in ARMS:
            a=r["arms"][arm]
            require(len(a["rows"])==14,"complete original held")
            for q,row in zip(cohort(pattern),a["rows"],strict=True):
                answer=row["answer"]
                require(row["id"]==q["id"] and 1<=len(answer["tokens"])<=LIMIT
                        and row["assessment"]==assess(q,answer),"exact original held assessment")
            require(a["totals"]==totals(a["rows"]),"exact original held totals")
            current=[x["answer"]["prefix_sha256"] for x in a["rows"]]
            if prefixes is None:prefixes=current
            else:require(prefixes==current,"matched actual question prefixes")
            summary[arm]=a["totals"]
            if arm=="parent":
                require(a["state_sha256"]==PARENT,"exact original parent state")
                continue
            rec=r["construction"][arm];f=root/(arm+".safetensors")
            require(rec["status"]=="CONSTRUCTED" and rec["steps"]==16 and rec["rank"]==4
                    and rec["row_count"]==15 and rec["probe"]["passed"] is True
                    and sha(f)==rec["weight_file_sha256"] and a["state_sha256"]==rec["state_sha256"],
                    "exact original candidate receipt")
            d=load_file(str(f));require(set(d)=={"weight"},"exact candidate tensor key")
            w=d["weight"]
            require(w.shape==(3072,8192) and w.dtype==torch.bfloat16 and bool(torch.isfinite(w).all())
                    and tensor_hash(w)==rec["weight_tensor_sha256"],"exact candidate tensor identity")
            weights[arm]=w;relative[arm]=rec["realized_relative_change"]
        require(len({x["training_examples_sha256"] for x in r["construction"].values()})==1
                and len({(x["input_token_count"],x["target_token_count"]) for x in r["construction"].values()})==1,
                "matched original practice token material")
        return dict(pattern=pattern,zip_sha256=zip_pin,report_sha256=report_pin,
                    source=r["source"],geometry=g,geometry_scalar_abs_differences=differences,
                    rounded_update_geometry=infer(weights,relative),
                    totals=summary,merged_native_ce={k:r["construction"][k]["merged_native_ce"] for k in MODES},
                    material_receipts_verified=True,original_cold_receipt_verified=True,
                    independent_native_regeneration=False)

if __name__=="__main__":
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    p=argparse.ArgumentParser()
    for k in PATTERNS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    worlds={k:review(getattr(a,k),k) for k in PATTERNS}
    require(worlds[PATTERNS[0]]["source"]==worlds[PATTERNS[1]]["source"],"same exact parent across original worlds")
    total={arm:{key:sum(w["totals"][arm][key] for w in worlds.values())
                for key in ("recall","conditional","opposing_pairs","retention","wrong_scope")} for arm in ARMS}
    dump(a.output,dict(contract="dev656-independent-original-scope-audit-v1",status="COMPLETED",
        worlds=worlds,aggregate=total,training_steps=0,native_generation_calls=0,
        original_held_regraded=False,semantic_qualification=False,admission=False))
