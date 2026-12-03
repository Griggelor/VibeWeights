"""Actual cross-version Q8 checkpoint/receipt proof with two code checkouts.

Save with the pinned dev131 code, restore with current code. Never mutate
historical journal rows to make them match. Synthetic weights test the
compatibility contract only, not a learned task or production acceptance.
"""
import argparse
import json
from pathlib import Path
import torch
import vibeweights
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,extract,_hash
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.q8_linear import Q8Linear
from vibeweights.blind_fragment import BlindFragmentCore,stage_blind
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_selection import _source
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_application import NativeApplication
from vibeweights.native_application_checkpoint import save_native_checkpoint,restore_native_checkpoint
from vibeweights.native_work_budget import exact_test_budget as work
from vibeweights.native_buffer_budget import exact_test_budget as buffers
from vibeweights.fragment_multiport import pack_ports

PARTS=[[0,1,1],[1,1,1],[1,0,0]]
EXPECTED=(-1.,1.,1.)
VERIFIER=_hash({"contract":"fixed-synthetic-compatibility-parity-v1","expected":EXPECTED})
LEGACY="native-buffer-budget-v1"
CURRENT="native-buffer-budget-v2"

def require(ok,why):
    if not ok:raise ContractError(why)
def write(path,record):
    path.write_text(json.dumps(record,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def rows(db):
    return db.db.execute("SELECT session,episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid").fetchall()
def make_material(root):
    from transformers import Qwen3Config,Qwen3ForCausalLM
    src=root/"synthetic";src.mkdir();torch.manual_seed(134001)
    model=Qwen3ForCausalLM(Qwen3Config(vocab_size=128,hidden_size=64,intermediate_size=128,
        num_hidden_layers=3,num_attention_heads=4,num_key_value_heads=2,head_dim=16,
        max_position_embeddings=128,tie_word_embeddings=True,use_sliding_window=False,attention_bias=False))
    model.save_pretrained(src,safe_serialization=True)
    (src/"LICENSE").write_text("Synthetic compatibility fixture.",encoding="utf-8")
    extract(src,root/"blocks",model_id="test/qwen3-synthetic",revision="0"*40,origin="SYNTHETIC",scales=[1,2])
    store=FragmentStore(root/"blocks",max_tokens=128)
    pins={i:(root/f"q8-{i}",stage_q8_block(store,i,root/f"q8-{i}")) for i in range(3)}
    pool=Q8NativePool(store,separator=1,materials=pins)
    for i,plan in enumerate(([[0,2]],[[1,3]])):
        stage_blind(pool,root/f"core-{i}",id=f"q{i}",count=3,plan=plan,seed=134+i)
    for i in range(3):
        path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
        path.rename(root/f"original-{i}.safetensors")
    write(root/"material.json",{str(i):sha for i,(_,sha) in pins.items()})
def load_cores(root):
    store=FragmentStore(root/"blocks",max_tokens=128)
    pins={int(i):(root/f"q8-{i}",sha) for i,sha in read(root/"material.json").items()}
    require(all(not (store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")).exists()
                for i in pins),"FP32 decoder block unexpectedly accessible")
    pool=Q8NativePool(store,separator=1,materials=pins)
    return pool,[BlindFragmentCore(pool,root/f"core-{i}") for i in range(2)]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase",choices=["save","restore"],required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--expected-package-root",type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();torch.set_num_threads(2)
    require(Path(vibeweights.__file__).resolve().is_relative_to(a.expected_package_root.resolve()),"incorrect code checkout imported")
    if a.phase=="save":root.mkdir(parents=True,exist_ok=False);make_material(root)
    pool,cores=load_cores(root);db=Cooperation(root/"population.sqlite")
    payload=pack_ports(PARTS);calls=[]
    def oracle(v):
        calls.append(v);return v==EXPECTED,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,EXPECTED))/3)
    try:
        if a.phase=="save":
            pop=SocialPopulation(db,cores,width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
            pop.run("s","init",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False)
            cap=plan_native_resources(pop,"s")["devices"]["cpu"]["required_bytes"]
            b=buffers(pop,payload,sorted(pop.cores));require(b["contract"]==LEGACY,"save must execute old v1 policy")
            app=NativeApplication(pop,"s",oracle=oracle,oracle_id="parity",weight_budgets={"cpu":cap},
                work_budget=work(pop,payload,sorted(pop.cores)),buffer_budget=b,diagnostic_all_active=True)
            app.prepare();response=app.run("legacy",[1.],PARTS,recall=False)
            sha=save_native_checkpoint(app,verifier_sha256=VERIFIER)
            write(root/"legacy.json",{"checkpoint":sha,"response":response,"rows_sha256":_hash(rows(db)),
                "row_count":len(rows(db)),"source":_source(pop,"s"),"cap":cap,"policy":LEGACY})
        else:
            saved=read(root/"legacy.json");original=rows(db)
            require(saved["policy"]==LEGACY and len(original)==saved["row_count"] and _hash(original)==saved["rows_sha256"],"legacy rows identity")
            app=restore_native_checkpoint(db,"s",saved["checkpoint"],cores=cores,oracle=oracle,oracle_id="parity",verifier_sha256=VERIFIER)
            require(app._buffers["contract"]==LEGACY and _source(app.population,"s")==saved["source"],"legacy checkpoint exact source")
            app.prepare()
            before=len(calls);forward_calls=[];real_forward=Q8Linear.forward
            def counted(self,*args,**kwargs):
                forward_calls.append(1);return real_forward(self,*args,**kwargs)
            Q8Linear.forward=counted
            try:
                replay=app.run("legacy",[1.],PARTS,recall=False)
                require(replay=={**saved["response"],"historical":True},"legacy historical response mismatch")
                require(not forward_calls and len(calls)==before and rows(db)==original,"legacy replay executed or mutated history")
                try:app.run("new",[1.],PARTS,recall=False)
                except ContractError as e:require("requires native-buffer-budget-v2" in str(e),"unexpected legacy new execution refusal")
                else:raise ContractError("legacy v1 allowed new Q8 execution")
                require(not forward_calls and len(calls)==before and rows(db)==original and _source(app.population,"s")==saved["source"],"legacy refusal changed journal or executed")
                pop=app.population;b=buffers(pop,payload,sorted(pop.cores))
                require(b["contract"]==CURRENT,"new explicit v2 policy")
                current=NativeApplication(pop,"s",oracle=oracle,oracle_id="parity",weight_budgets={"cpu":saved["cap"]},
                    work_budget=work(pop,payload,sorted(pop.cores)),buffer_budget=b,diagnostic_all_active=True)
                result=current.run("new",[1.],PARTS,recall=False)
                require(result["output"]==saved["response"]["output"] and result["verified"]==saved["response"]["verified"],"new same-material response mismatch")
                require(bool(forward_calls) and len(calls)>before,"new execution missing")
                require(rows(db)[:len(original)]==original,"historical rows rewritten")
                raw=db.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='new'").fetchone()[0]
                require(json.loads(raw)["native_buffer_budget"]["contract"]==CURRENT,"new persisted policy")
                new_sha=save_native_checkpoint(current,verifier_sha256=VERIFIER)
                require(new_sha!=saved["checkpoint"],"checkpoint did not advance")
                report={"status":"COMPLETED","legacy_policy":LEGACY,"new_policy":CURRENT,
                    "legacy_checkpoint":saved["checkpoint"],"new_checkpoint":new_sha,
                    "legacy_receipt_sha256":replay["receipt_sha256"],"old_rows_sha256":saved["rows_sha256"],
                    "historical_replay_exact":True,"historical_rows_unchanged":True,
                    "legacy_fresh_execution_refused":True,"original_free_reload":True,
                    "new_v2_execution":True,"new_forward_calls":len(forward_calls),"new_verifier_calls":len(calls)-before,
                    "new_receipt_sha256":result["receipt_sha256"],"verified":result["verified"]}
                write(root/"report.json",report);print(json.dumps(report,indent=2))
            finally:Q8Linear.forward=real_forward
    finally:db.close()
if __name__=="__main__":main()
