"""Original full 13-row Lantern cache; exact original source, basis and token identities.
Prospective full native reference re-run; no fit or held activation.
"""
import argparse
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.esa_gradient_reference import gradient_metrics,within_limits
from vibeweights.esa_matched_scope_cohort import manifest,PARENT,pin
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,assert_source
from vibeweights.native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT,COSINE_MIN
from vibeweights.dialogue_learning import require
from vibeweights.native_full_material import tensor_sha
from audit_esa_matched_scope_sources import read_original,checked_zip
from probe_esa_matched_scope_source import setup,source,practice_examples,dump,read,sha,license_copy
from cohort_retention_rehearsal_semantic import examples as anchor_examples
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_esa_gradient_reference import gradient,MODES,CHUNK
import json

CONTRACT="esa2l-lantern-gradient-transfer-v1"

def experiment(path,expected,output,cold):
    rec,fs,orig=read_original("lantern",path,expected)
    require(fs is not None and not rec["qualified"],"exact original negative constructed source")
    m,t,info,name,module=source(expected=orig["source"])
    anchor=json.loads(checked_zip(path,expected)["anchors.json"])
    require(anchor["payload"]["rows"]==orig["anchor_attempts"],"exact original verified rehearsal anchors")
    p=manifest("lantern")["payload"]
    ex=practice_examples(t,info,p)+anchor_examples(t,info,anchor,PARENT)
    token_pin=pin([{k:tensor_hash(e[k]) for k in ("input_ids","target_ids")} for e in ex])
    require(len(ex)==13 and token_pin==orig["practice_token_sha256"],"exact original practice tokens")
    cache=TargetTailReplay(m,ex);assert_source(cache)
    require(cache.cache_sha==orig["construction"]["cache_sha256"],"exact original full training cache")
    # Original saved right is the actual fitted basis; never fit a new basis to held material.
    right=torch.from_numpy(fs["right"]).contiguous()
    require(torch.equal(right,basis(cache,"aligned").T.contiguous())
            and tensor_sha(right.T.contiguous())==orig["construction"]["probe"]["basis_sha256"],
            "exact original probe basis")
    seed=525;gen=torch.Generator().manual_seed(seed)
    lefts={"zero":torch.zeros(module.weight.shape[0],4),
           "nonzero":torch.randn(module.weight.shape[0],4,generator=gen)*.001}
    material={"right":right,**{"left_"+k:v for k,v in lefts.items()}}
    cases={}
    if cold:
        prior=read(output/"report.json")
        require(prior["contract"]==CONTRACT and prior["original"]==rec and prior["cache_sha256"]==cache.cache_sha
                and prior["practice_token_sha256"]==token_pin and sha(output/"gradients.safetensors")==prior["tensor_file_sha256"],
                "exact original full cohort reference receipt")
        stored=load_file(str(output/"gradients.safetensors"))
        require({k:tensor_hash(v) for k,v in stored.items()}==prior["tensor_sha256"]
                and all(tensor_hash(v)==tensor_hash(stored[k]) for k,v in material.items()),"exact original probe material")
    else:
        output.mkdir(parents=True,exist_ok=False)
        license_copy(output,info)
    for kind,left0 in lefts.items():
        modes=("full-forward-vjp64","cached-fp32-backward") if cold else MODES
        rows={}
        for mode in modes:
            g,r=gradient(m,cache,right,left0.clone().requires_grad_(),mode)
            key=kind+"__"+mode;material[key]=g;rows[mode]=r
            if cold:
                old=prior["cases"][kind]["modes"][mode]
                require(r["ce"]==old["ce"] and r["target_logits_sha256"]==old["target_logits_sha256"]
                        and tensor_hash(g)==tensor_hash(stored[key]),"exact cold candidate regeneration")
        if not cold:
            base=rows["full-native"];comparisons={}
            for mode in MODES[1:]:
                v=rows[mode];met=gradient_metrics(material[kind+"__full-native"],material[kind+"__"+mode])
                same=base["ce"]==v["ce"] and base["target_logits_sha256"]==v["target_logits_sha256"]
                comparisons[mode]=dict(metrics=met,exact_ce_and_logits=same,
                    approximate_bound_passed=same and within_limits(met,RELATIVE_GRADIENT_LIMIT,COSINE_MIN),
                    speedup=base["seconds"]/v["seconds"] if v["seconds"]>0 else None)
            cases[kind]=dict(modes=rows,comparisons=comparisons)
            # Preserve partial work as such if later native computation fails.
            save_file(material,str(output/"partial-gradients.safetensors"))
            dump(output/"partial.json",dict(status="IN_PROGRESS",cases=cases,admission=False))
        assert_source(cache)
    require(model_hash(m)==PARENT,"unchanged native source")
    if cold:
        dump(output/"cold.json",dict(status="COLD_EXACT_CANDIDATES",report_sha256=sha(output/"report.json"),
            candidate_gradients_regenerated=True,full_native_reference_regenerated=False,admission=False))
        return
    save_file(material,str(output/"gradients.safetensors"))
    report=dict(contract=CONTRACT,status="COMPLETED",original=rec,source=info,projection=name,
        practice_ids=[e["lesson_id"] for e in ex],practice_token_sha256=token_pin,cache_sha256=cache.cache_sha,
        capture_seconds=cache.capture_seconds,rank=4,seed=seed,chunk=CHUNK,
        original_probe=orig["construction"]["probe"],cases=cases,
        limits=dict(relative_l2=RELATIVE_GRADIENT_LIMIT,cosine=COSINE_MIN),
        candidate_probe_passed={mode:all(cases[k]["comparisons"][mode]["approximate_bound_passed"] for k in cases) for mode in MODES[1:]},
        tensor_sha256={k:tensor_hash(v) for k,v in material.items()},tensor_file_sha256=sha(output/"gradients.safetensors"),
        training_steps=0,held_used_for_gradient=False,original_gate_unchanged=True,full_native_reference_retained=True,
        qualification_scope="exact original Lantern 13-row practice cache and rank-four basis only",
        production_qualified=False,admission=False)
    dump(output/"report.json",report)
    (output/"partial-gradients.safetensors").unlink()
    (output/"partial.json").unlink()

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();experiment(a.zip,a.sha256,a.output,a.phase=="cold")
