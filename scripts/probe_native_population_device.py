"""Technical mixed-native population/device/weight-budget probe, not competence training."""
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

TOKENIZER_SHA="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"

def require(ok,why):
    if not ok:raise ContractError(why)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device",required=True)
    p.add_argument("--require-windows",action="store_true")
    p.add_argument('--q8',action='store_true',help='explicit experimental Q8 block material')
    p.add_argument('--retention-diagnostic',action='store_true',help='fixed matched frozen diagnostic cases')
    p.add_argument("--budget-bytes",type=int,required=True)
    p.add_argument("--olmicro-data",type=Path,required=True)
    p.add_argument("--olmicro-pins",type=Path,required=True)
    p.add_argument("--wsp-source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.require_windows or platform.system()=="Windows","Windows required")
    require(0<a.budget_bytes<2**63,"explicit positive weight budget")
    device=resolve_device(a.device);torch.set_num_threads(2)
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
        # Fixed technical all-active test, not a production routing policy.
        first=memory.measure("initial_admission_and_inference",lambda:pop.run("s","before",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False))
        require(tuple(first["contributions"]["w0"])==expected,"independent WSP oracle")
        require(set(first["contributions"])==set(pop.cores),"mixed native invocation")
        identities=dict(pop.identities);source=_source(pop,"s")
        # Explicit test-only cold-runtime reset at idle; never automatic
        # eviction of active owners in the production resource manager.
        def drop_owned():
            for c in qs:c.release_adapter()
            pool.trim([]);o.release_adapter();kernel.release_weights();wkernel.release_weights()
        memory.measure("release_owned_weights",drop_owned)
        cold=plan_native_resources(pop,"s")
        d=str(device)
        require(set(cold["devices"])=={d} and not cold["unmanaged"],"single managed device")
        target=cold["devices"][d]["required_bytes"]
        require(target>0 and cold["devices"][d]["resident_bytes"]==0,"cold owned payload")
        try:prepare_native_resources(pop,"s",budgets={d:target-1})
        except ContractError as exc:
            require("budget exceeded" in str(exc),"wrong refusal")
        else:raise ContractError("insufficient budget accepted")
        require(plan_native_resources(pop,"s")==cold,"budget rejection mutated resources")
        prepared=memory.measure("cold_weight_preparation",lambda:prepare_native_resources(pop,"s",budgets={d:a.budget_bytes}))
        require(prepared["after"]["devices"][d]["resident_bytes"]==target,"resident target")
        require(set(pool.blocks)=={0,1,2},"shared native blocks")
        require(_source(pop,"s")==source and pop.identities==identities,"preparation changed history")
        # Diagnostic exact logical limits, not an inferred production policy.
        work_budget=exact_test_budget(pop,payload,sorted(pop.cores))
        too_small={**work_budget,"core_calls":work_budget["core_calls"]-1}
        try:pop.run("s","after",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False,native_work_budget=too_small)
        except ContractError as exc:require("native work budget exceeded" in str(exc),"wrong work refusal")
        else:raise ContractError("insufficient work budget accepted")
        require(_source(pop,"s")==source,"work refusal mutated history")
        buffer_budget=exact_buffer_budget(pop,payload,sorted(pop.cores))
        q8_workspace_proof=None
        if a.q8:
            from vibeweights.native_buffer_budget import POLICY,POLICY_V2,NAMES,Q8_WORKSPACE
            require(buffer_budget["contract"]==POLICY_V2,"Q8 v2 buffer policy")
            cap=buffer_budget["devices"][d][Q8_WORKSPACE]
            require(cap>0,"Q8 workspace preflight cap")
            too_small=json.loads(json.dumps(buffer_budget));too_small["devices"][d][Q8_WORKSPACE]=cap-1
            legacy={"contract":POLICY,"devices":{d:{k:buffer_budget["devices"][d][k] for k in NAMES}}}
            for limits,why in ((too_small,"Q8 linear explicit workspace budget exceeded"),(legacy,"requires native-buffer-budget-v2")):
                try:pop.run("s","after",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False,native_work_budget=work_budget,native_buffer_budget=limits)
                except ContractError as exc:require(why in str(exc),"wrong Q8 buffer refusal")
                else:raise ContractError("Q8 invalid workspace cap accepted")
                require(_source(pop,"s")==source,"Q8 workspace refusal mutated history")
            q8_workspace_proof={"cap_bytes":cap,"one_byte_under_rejected":True,"legacy_new_execution_rejected":True,"source_unchanged":True}
        limited=json.loads(json.dumps(buffer_budget))
        limited["devices"][d]["LoopedWSP K/V cache"]-=1
        try:pop.run("s","after",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,recall=False,native_work_budget=work_budget,native_buffer_budget=limited)
        except ContractError as exc:require("LoopedWSP K/V cache budget exceeded" in str(exc),"wrong buffer refusal")
        else:raise ContractError("insufficient buffer budget accepted")
        require(_source(pop,"s")==source,"buffer refusal mutated history")
        app=NativeApplication(pop,"s",oracle=oracle,oracle_id="parity",weight_budgets={d:a.budget_bytes},
                              work_budget=work_budget,buffer_budget=buffer_budget,diagnostic_all_active=True)
        parts=[[alphabet[v][0] for v in group] for group in bits]
        response=memory.measure("budgeted_warm_inference",lambda:app.run("after",[1.],parts,learn=False,recall=False))
        raw,receipt_sha=db.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",("s","after")).fetchone()
        second=json.loads(raw)
        require(response["receipt_sha256"]==receipt_sha and response["output"]==second["released"],"application verified release")
        require(response["verified"]==second["verified"] and "candidate" not in response,"application candidate isolation")
        replay=app.run("after",[1.],parts,learn=False,recall=False)
        require(replay=={**response,"historical":True},"application historical replay")
        require(second["contributions"]==first["contributions"] and second["candidate"]==first["candidate"]
             and second["verified"]==first["verified"],"same-device replay")
        require(all(v.device==device for c in qs for v in c.resident_adapter().values()),"Qwen adapter device")
        require(pool.embedding.device==device and all(p.device==device for layer in pool.blocks.values() for p in layer.state_dict().values()),"Qwen native device")
        require(all(v.device==device for v in kernel._t.values()) and all(v.device==device for v in o._t.values()),"Olmicro material device")
        require(all(v.device==device for v in wkernel._torch_tensors().values()),"WSP material device")
        diagnostic=[]
        if a.retention_diagnostic:
            # Fixed fresh cases, not a learned Qwen competence or promotion gate.
            import random
            rng=random.Random(128003)
            for i in range(12):
                groups=[[rng.randrange(2) for _ in range(2+(i+j)%7)] for j in range(3)]
                expected=tuple(float(2*(sum(group)%2)-1) for group in groups)
                parts=[[alphabet[v][0] for v in group] for group in groups]
                pl=pack_ports(parts)
                case_app=NativeApplication(pop,'s',oracle=oracle,oracle_id='parity',weight_budgets={d:a.budget_bytes},
                    work_budget=exact_test_budget(pop,pl,sorted(pop.cores)),
                    buffer_budget=exact_buffer_budget(pop,pl,sorted(pop.cores)),diagnostic_all_active=True)
                rr=case_app.run(f'diagnostic-{i}',[1.],parts,learn=False,recall=False)
                raw=db.db.execute('SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?',('s',f'diagnostic-{i}')).fetchone()[0]
                receipt=json.loads(raw)
                require(tuple(receipt['contributions']['w0'])==expected,'diagnostic independent WSP oracle')
                diagnostic.append({'case':i,'bits':groups,'expected':list(expected),'response':rr,'contributions':receipt['contributions']})
        if q8_workspace_proof is not None:
            q8_workspace_proof["ordered_runtime_boundaries_verified"]=True
            q8_workspace_proof["historical_replay_verified"]=True
        report={"status":"COMPLETED","q8_workspace_proof":q8_workspace_proof,"precision":"Q8" if a.q8 else "FP32","retention_diagnostic":diagnostic,"scope":"technical all-active mixed native device and persistent owned-weight budget, no competence or physical UMA acceptance",
            "device":d,"budget_bytes":a.budget_bytes,"required_bytes":target,"initial_telemetry":initial,
            "model_identities":identities,"population_sha256":_hash(pop.spec),"cold":cold,
            "prepared":prepared,"budget_rejected_without_allocation":True,
            "same_device_replay":True,"independent_wsp_oracle":True,
            "native_work_budget":second["native_work_budget"],"insufficient_work_rejected":True,
            "native_buffer_budget":second["native_buffer_budget"],"insufficient_buffer_rejected":True,
            "combined_verified":second["verified"],"combined_candidate":second["candidate"],
            "contributions":second["contributions"],"final_telemetry":device_memory_snapshot(device),
            "scoped_memory":memory.report(),"application_response":response,"application_historical_replay":True}
        (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        print(json.dumps({k:v for k,v in report.items() if k not in ("cold","prepared")},indent=2))
    finally:db.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
