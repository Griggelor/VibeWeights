"""Real separate-process mixed Q8/WSP/Olmicro registry restart, no competence claim."""
import argparse
import json
import platform
import shutil
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.execution_device import resolve_device
from vibeweights.native_resources import plan_native_resources,prepare_native_resources,device_memory_snapshot
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_application import NativeApplication
from vibeweights.scoped_memory import ScopedMemory
from vibeweights.native_buffer_budget import exact_test_budget as exact_buffer_budget
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,FEATURE_SEGMENTS
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.olmicro_native import NativeOlmicroPrefix
from vibeweights.olmicro_social import ExactTokenTransport,OlmicroPortCore,stage_olmicro,MATERIAL_SHA
from vibeweights.fragment_multiport import pack_ports
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_selection import _source
from vibeweights.factory import digest
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint

TOKENIZER_SHA="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"

def require(ok,why):
    if not ok:raise ContractError(why)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase",choices=["save","restore"],required=True)
    p.add_argument("--material-root",type=Path,required=True)
    p.add_argument("--device",default="cpu")
    p.add_argument("--require-windows",action="store_true")
    p.add_argument('--q8',action='store_true',help='explicit experimental Q8 block material')
    p.add_argument('--retention-diagnostic',action='store_true',help='fixed matched frozen diagnostic cases')
    p.add_argument("--budget-bytes",type=int,default=2147483648)
    p.add_argument("--olmicro-data",type=Path)
    p.add_argument("--olmicro-pins",type=Path)
    p.add_argument("--wsp-source",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.phase=="restore":return restore(a)
    require(a.olmicro_data is not None and a.olmicro_pins is not None and a.wsp_source is not None,"save material inputs")
    require(not a.require_windows or platform.system()=="Windows","Windows required")
    require(0<a.budget_bytes<2**63,"explicit positive weight budget")
    device=resolve_device(a.device);torch.set_num_threads(2)
    require(a.q8,"registry real reference requires explicit Q8")
    a.output.mkdir(parents=True,exist_ok=False)
    initial=device_memory_snapshot(device)
    memory=ScopedMemory(device)
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    qwen=Path(snapshot_download(MODEL_ID,revision=REVISION,
                     allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    require(digest(qwen/"tokenizer.json")==TOKENIZER_SHA,"Qwen tokenizer pin")
    # HF cached snapshots can contain symlinks; transport requires an owned
    # regular file and validates its unchanged pinned digest.
    source_tokenizer=a.output/"qwen-tokenizer.json"
    shutil.copyfile(qwen/"tokenizer.json",source_tokenizer)
    require(not source_tokenizer.is_symlink() and digest(source_tokenizer)==TOKENIZER_SHA,"Qwen tokenizer copy pin")
    extract(qwen,a.output/"qwen",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(a.output/'qwen',device=device,max_tokens=128)
    if a.q8:
        from vibeweights.q8_material import stage_q8_block
        from vibeweights.q8_population import Q8NativePool
        cpu=FragmentStore(store.root,device='cpu',max_tokens=128)
        materials={i:(a.output/'q8'/str(i),stage_q8_block(cpu,i,a.output/'q8'/str(i))) for i in range(3)}
        pool=Q8NativePool(store,separator=1,materials=materials)
        # Only the probe-owned extracted block copies are removed from the load path.
        for i in range(3):
            path=store.root/(store.manifest['blocks'][i]['sha256']+'.safetensors')
            path.rename(a.output/('original-'+str(i)+'.safetensors'))
    else:
        pool=BlindNativePool(store,separator=1)
    qs=[]
    for i,plan in enumerate(([[0,2]],[[1,3]])):
        root=a.output/f"q{i}";stage_blind(pool,root,id=f"q{i}",count=3,plan=plan,
                    seed=115001+i,feature_mode=FEATURE_SEGMENTS)
        qs.append(BlindFragmentCore(pool,root))
    pins=json.loads(a.olmicro_pins.read_text());receipt=json.loads((a.olmicro_data/"source-receipt.json").read_text())
    require(receipt["revision"]==pins["revision"] and receipt["files"]==pins["files"],"Olmicro pinned receipt")
    kernel=NativeOlmicroPrefix.from_source(a.olmicro_data/"model",receipt,a.output/"olmicro.safetensors",device=device)
    require(kernel.sha256==MATERIAL_SHA,"Olmicro prefix pin")
    transport=ExactTokenTransport(source_tokenizer,a.olmicro_data/"model/tokenizer.json",source_sha256=TOKENIZER_SHA)
    stage_olmicro(kernel,transport,a.output/"o0",id="o0",count=3,seed=101001)
    o=OlmicroPortCore(kernel,transport,a.output/"o0")
    tok=Tokenizer.from_file(str(source_tokenizer))
    alphabet=[tok.encode(x,add_special_tokens=False).ids for x in ("0","1")]
    require(all(len(x)==1 for x in alphabet) and alphabet[0]!=alphabet[1],"binary numeric transport")
    wkernel=LoopedParityCore(a.wsp_source,device=device)
    w=LoopedPortCore("w0",wkernel,count=3,alphabet=tuple(x[0] for x in alphabet),transport_sha256=TOKENIZER_SHA)
    cores=[*qs,o,w]
    bits=[(0,1,1),(1,0,0,1),(1,1,1)]
    payload=pack_ports([[alphabet[v][0] for v in group] for group in bits])
    expected=tuple(float(2*(sum(group)%2)-1) for group in bits)
    def oracle(value):
        return value==expected,max(-1.,1.-sum(abs(x-y) for x,y in zip(value,expected))/3)
    db=Cooperation(a.output/"population.sqlite")
    try:
        pop=SocialPopulation(db,cores,width=1,credit_policy="isolated-activation-v2",
             impulse_source_sha256="1"*64,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        first=pop.run("s","init",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False)
        require(tuple(first["contributions"]["w0"])==expected,"independent WSP oracle")
        d=str(device)
        cap=plan_native_resources(pop,"s")["devices"][d]["required_bytes"]
        app=NativeApplication(pop,"s",oracle=oracle,oracle_id="parity",weight_budgets={d:cap},
            work_budget=exact_test_budget(pop,payload,sorted(pop.cores)),
            buffer_budget=exact_buffer_budget(pop,payload,sorted(pop.cores)),diagnostic_all_active=True)
        app.prepare()
        parts=[[alphabet[v][0] for v in group] for group in bits]
        response=app.run("saved",[1.],parts,recall=False)
        verifier=_hash(["mixed-parity-reference-v1",list(expected)])
        registry=save_registered_checkpoint(app,material_root=a.material_root,verifier_sha256=verifier)
        require(registry==save_registered_checkpoint(app,material_root=a.material_root,verifier_sha256=verifier),"registry idempotence")
        info={"registry":registry,"response":response,"parts":parts,"expected":list(expected),"verifier":verifier,
              "source":_source(pop,"s"),"owned_bytes":cap,"identities":pop.identities,
              "receipt":json.loads(db.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='saved'").fetchone()[0])}
        (a.output/"registry.json").write_text(json.dumps(info,indent=2),encoding="utf-8")
    finally:db.close()

def restore(a):
    torch.set_num_threads(2)
    info=json.loads((a.output/"registry.json").read_text(encoding="utf-8"))
    expected=tuple(info["expected"]);calls=[]
    def oracle(value):
        calls.append(value);return value==expected,max(-1.,1.-sum(abs(x-y) for x,y in zip(value,expected))/3)
    db=Cooperation(a.output/"population.sqlite")
    try:
        # Caller supplies NO expert, pool, tokenizer or material paths besides root.
        app=restore_registered_checkpoint(db,"s",info["registry"],material_root=a.material_root,
            oracle=oracle,oracle_id="parity",verifier_sha256=info["verifier"])
        pop=app.population;plan=plan_native_resources(pop,"s")
        require(pop.identities==info["identities"] and plan["source"]==info["source"],"registry exact source")
        require(not calls and all(v["resident_bytes"]==0 for v in plan["devices"].values()),"registry cold restore")
        require(pop.cores["q0"].pool is pop.cores["q1"].pool,"registry shared Q8 pool")
        try:app.run("new",[1.],info["parts"],recall=False)
        except ContractError as e:require("explicit preparation required" in str(e),"registry cold refusal")
        else:raise ContractError("registry ran cold")
        app.prepare()
        replay=app.run("saved",[1.],info["parts"],recall=False)
        require(replay=={**info["response"],"historical":True} and not calls,"registry exact historical replay")
        result=app.run("new",[1.],info["parts"],recall=False)
        new=json.loads(db.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='new'").fetchone()[0])
        require(new["contributions"]==info["receipt"]["contributions"] and new["candidate"]==info["receipt"]["candidate"]
            and result["output"]==info["response"]["output"] and result["verified"]==info["response"]["verified"] and bool(calls),"registry same material execution")
        report={"status":"COMPLETED","registry":info["registry"],"families":3,"owners":len(pop.cores),
                "shared_q8_pool":True,"cold_restore":True,"explicit_prepare":True,"exact_historical_replay":True,
                "same_native_contributions":True,"new_verifier_calls":len(calls),"verified":result["verified"],
                "owned_bytes":info["owned_bytes"],"original_free_q8_reload":True}
        (a.output/"registry-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print(json.dumps(report,indent=2))
    finally:db.close()

if __name__=="__main__":main()
