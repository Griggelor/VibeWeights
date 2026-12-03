import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.reachability_weights import stage
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_protocol import encode,closure_oracle
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_work_budget import exact_test_budget as work,check as check_work,POLICY_V2 as WORK_V2
from vibeweights.native_buffer_budget import exact_test_budget as buffers,check as check_buffers,POLICY_V3,GRAPH_WORKSPACE
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_selection import _source

def test_managed_graph_restart(tmp_path):
    a=GraphNativeCore(tmp_path/"a",expected_sha256=stage(tmp_path/"a",id="a"),count=3)
    b=GraphNativeCore(tmp_path/"b",expected_sha256=train(tmp_path/"b",id="b",seed=144001,mode="trained",examples=teacher_examples()),count=3)
    parts=[graph_part(encode(4,[(0,1),(1,2)],s,t)) for s,t in [(0,2),(2,0),(0,3)]]
    payload=pack_ports(parts);target=tuple(2.*closure_oracle(p[1:])-1. for p in parts)
    calls=[]
    def oracle(v):
        calls.append(v)
        # Accept matching signed claims even when identical redundant votes add.
        signs=tuple(1. if x>0 else -1. if x<0 else 0. for x in v)
        return signs==target,sum(x==y for x,y in zip(signs,target))/3
    db=Cooperation(tmp_path/"pop.sqlite")
    try:
        assert a.resident_weight_bytes()==b.resident_weight_bytes()==0
        with pytest.raises(ContractError):a.contribute(payload)
        with pytest.raises(ContractError):SocialPopulation(db,[a],width=1)
        p=SocialPopulation(db,[a],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        p.run("s","genesis",[1.],payload,oracle,oracle_id="graph",all_active=True,learn=False)
        old=_source(p,"s");heads=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        p=p.extend("s",[b],expected_sha=_hash(p.spec))
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==heads
        owners=sorted(p.cores);w=work(p,payload,owners);buf=buffers(p,payload,owners)
        assert w["contract"]==WORK_V2 and buf["contract"]==POLICY_V3
        assert sum(v["dense_macs"] for v in w["native"].values())==3*(291756+267996)
        cap=plan_native_resources(p,"s")["devices"]["cpu"]["required_bytes"]
        assert cap==107956+99220
        a.release_weights();b.release_weights()
        with pytest.raises(ContractError):prepare_native_resources(p,"s",budgets={"cpu":cap-1})
        assert a.resident_weight_bytes()==b.resident_weight_bytes()==0
        app=NativeApplication(p,"s",oracle=oracle,oracle_id="graph",weight_budgets={"cpu":cap},work_budget=w,buffer_budget=buf,diagnostic_all_active=True)
        with pytest.raises(ContractError):app.run("cold",[1.],parts)
        app.prepare()
        assert a.contribute(payload)==b.contribute(payload)==target
        assert a.contribute(pack_ports([[0],[1],[2]]))==(0.,0.,0.)
        source=_source(p,"s");n=len(calls)
        wbad={**w,"native":{k:dict(v) for k,v in w["native"].items()}}
        wbad["native"][a.material_sha256]["dense_macs"]-=1
        with pytest.raises(ContractError):p.run("s","bad-work",[1.],payload,oracle,oracle_id="graph",all_active=True,learn=False,native_work_budget=wbad)
        bbad={**buf,"devices":{"cpu":dict(buf["devices"]["cpu"])}}
        bbad["devices"]["cpu"][GRAPH_WORKSPACE]-=1
        with pytest.raises(ContractError):p.run("s","bad-buffer",[1.],payload,oracle,oracle_id="graph",all_active=True,learn=False,native_buffer_budget=bbad)
        assert _source(p,"s")==source and len(calls)==n
        result=app.run("verified",[1.],parts,recall=False)
        assert result["verified"]
        pin=save_registered_checkpoint(app,material_root=tmp_path,verifier_sha256="2"*64)
        n=len(calls)
        restored=restore_registered_checkpoint(db,"s",pin,material_root=tmp_path,oracle=oracle,oracle_id="graph",verifier_sha256="2"*64)
        assert restored._resource_plan()["devices"]["cpu"]["resident_bytes"]==0
        restored.prepare();again=restored.run("verified",[1.],parts,recall=False)
        assert again["historical"] and again["receipt_sha256"]==result["receipt_sha256"] and len(calls)==n
        assert restored.run("fresh",[1.],parts,recall=False)["verified"]
        assert len(calls)>n
    finally:db.close()
