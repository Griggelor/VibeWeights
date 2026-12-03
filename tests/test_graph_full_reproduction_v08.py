import shutil
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.graph_full_reproduction import stage_graph_expert,verify_parent_boundary
from vibeweights.reachability_weights import stage
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.reachability_protocol import encode
from vibeweights.fragment_multiport import pack_ports
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_selection import _source
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_work_budget import exact_test_budget as work
from vibeweights.native_buffer_budget import exact_test_budget as buffers
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint

@pytest.mark.parametrize("kind",["direct","trained"])
def test_full_graph_generation(tmp_path,kind):
    root=tmp_path/"parent";pin=stage(root,id="parent") if kind=="direct" else train(root,id="parent",seed=144001,mode="trained",examples=teacher_examples())
    a=GraphNativeCore(root,expected_sha256=pin,count=3)
    parts=[graph_part(encode(4,[(0,1),(1,2)],s,t)) for s,t in [(0,2),(2,0),(0,3)]]
    payload=pack_ports(parts);target=(1.,-1.,-1.)
    def oracle(v):
        signs=tuple(1. if x>0 else -1. if x<0 else 0. for x in v)
        return signs==target,sum(x==y for x,y in zip(signs,target))/3
    db=Cooperation(tmp_path/"pop.sqlite")
    try:
        pop=SocialPopulation(db,[a],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        pop.run("s","genesis",[1.],payload,oracle,oracle_id="graph",all_active=True,learn=False,recall=False)
        before=_source(pop,"s");t={k:v.clone() for k,v in a._kernel.t.items()}
        children={}
        for name,rate in (("clone",0.),("mutant",.05),("repeat",.05)):
            p=stage_graph_expert(pop,"s",tmp_path/name,parent_id="parent",id=name,seed=147001,rate=rate)
            c=GraphNativeCore(tmp_path/name,expected_sha256=p,count=3);c.assert_live();children[name]=c
            assert all(v.data_ptr()!=a._kernel.t[k].data_ptr() for k,v in c._kernel.t.items())
        c,m,z=[children[k] for k in ("clone","mutant","repeat")]
        assert c.contribute(payload)==a.contribute(payload)==target
        assert c._manifest()["weights_sha256"]==a._manifest()["weights_sha256"]
        assert m._manifest()["weights_sha256"]==z._manifest()["weights_sha256"]
        assert all(v["changed"]>0 for v in m._manifest()["metrics"].values())
        assert all(torch.equal(v,a._kernel.t[k]) for k,v in t.items()) and _source(pop,"s")==before
        with pytest.raises(ContractError):verify_parent_boundary(db,"other",m._manifest())
        heads=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        pop=pop.extend("s",[c,m],expected_sha=_hash(pop.spec))
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==heads
        owners=sorted(pop.cores);cap=plan_native_resources(pop,"s")["devices"]["cpu"]["required_bytes"]
        assert cap==3*a.required_weight_bytes
        app=NativeApplication(pop,"s",oracle=oracle,oracle_id="graph",weight_budgets={"cpu":cap},
            work_budget=work(pop,payload,owners),buffer_budget=buffers(pop,payload,owners),diagnostic_all_active=True)
        app.prepare();app.run("next",[1.],parts,recall=False)
        registry=save_registered_checkpoint(app,material_root=tmp_path,verifier_sha256="2"*64)
        restored=restore_registered_checkpoint(db,"s",registry,material_root=tmp_path,oracle=oracle,oracle_id="graph",verifier_sha256="2"*64)
        assert restored._resource_plan()["devices"]["cpu"]["resident_bytes"]==0
        restored.prepare()
        assert restored.run("next",[1.],parts,recall=False)["historical"]
        # Second generation derives from already evaluated descendant.
        p2=stage_graph_expert(pop,"s",tmp_path/"grandchild",parent_id="mutant",id="grandchild",seed=147002)
        g=GraphNativeCore(tmp_path/"grandchild",expected_sha256=p2,count=3);g.assert_live()
        old=g.contribute(payload);g.release_weights()
        for v in list(pop.cores.values())+[z]+list(restored.population.cores.values()):v.release_weights()
        # Independent child rehydration needs no parent weights or recipe.
        root.rename(tmp_path/"hidden-parent");(tmp_path/"mutant").rename(tmp_path/"hidden-mutant")
        g.assert_live();assert g.contribute(payload)==old
        shutil.copytree(tmp_path/"grandchild",tmp_path/"bad")
        with (tmp_path/"bad"/"weights.safetensors").open("ab") as h:h.write(b"x")
        with pytest.raises(ContractError):GraphNativeCore(tmp_path/"bad",expected_sha256=p2,count=3).assert_live()
    finally:db.close()
