import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.reachability_protocol import encode,closure_oracle
from vibeweights.fragment_multiport import pack_ports
from vibeweights.local_reproduction import plan_generation,stage_request,CONTRACT,CONTRACT_V2,CONTRACT_V3,GRAPH_MODE
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash

def test_local_graph_requests_actual_distinct_experience(tmp_path):
    root=tmp_path/"parent";pin=stage(root,id="parent",seed=144001,mode="trained",examples=teacher_examples())
    a=GraphNativeCore(root,expected_sha256=pin,count=3)
    db=Cooperation(tmp_path/"p.db")
    try:
        p=SocialPopulation(db,[a],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        def run(pop,ep,i,*,unsupported=False,noise=0):
            edges=[(0,1),(1,4)]+[e for j,e in enumerate(((0,2),(2,3),(3,4),(1,3))) if i>>j&1]
            q=encode(5,edges,0,4);payload=pack_ports([[99,noise],[99,2],[99,3]] if unsupported else [graph_part(q),[99,noise],[99,3]])
            target=(0.,0.,0.) if unsupported else (2.*closure_oracle(q)-1.,0.,0.)
            return pop.run("s",ep,[1.],payload,lambda v:(v==target, sum(x==y and y!=0 for x,y in zip(v,target))/3),
                oracle_id="test",all_active=True,learn=True,recall=False)
        run(p,"init",0)
        opt=dict(after_episode="init",oracle_id="test",seed=151001,max_births=1)
        assert plan_generation(p,"s",**opt)["contract"]==CONTRACT
        assert plan_generation(p,"s",**opt,full_q8=True)["contract"]==CONTRACT_V2
        for i in range(8):run(p,f"unsupported-{i}",0,unsupported=True,noise=i)
        for i in range(7):run(p,f"practice-{i}",i)
        for i in range(4):run(p,f"duplicate-{i}",0,noise=i+10)
        assert not plan_generation(p,"s",**opt,full_graph=True)["chosen"]
        run(p,"practice-7",7)
        # Journal tail does not itself need to be a supported graph.
        run(p,"unrelated",0,unsupported=True,noise=100)
        before=_source(p,"s");plan=plan_generation(p,"s",**opt,full_graph=True)
        assert plan["contract"]==CONTRACT_V3 and plan["graph_eligible"]==plan["graph_experienced"]==["parent"]
        assert plan==plan_generation(p,"s",**opt,full_graph=True)
        assert plan_generation(p,"s",**opt,full_graph=True,full_q8=True)["full_q8"] is True
        req=plan["requests"][0];rid=plan["chosen"][0]
        assert req["id"]==rid and req["mode"]==GRAPH_MODE
        forged=copy.deepcopy(plan);forged["requests"][0]["seed"]+=1
        with pytest.raises(ContractError):stage_request(p,forged,rid,tmp_path/"bad")
        assert not (tmp_path/"bad").exists()
        heads=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        staged=stage_request(p,plan,rid,tmp_path/"child")
        proof=staged["manifest"]["parent"]["local_experience"]
        assert len(proof["sources"])==8 and proof["after"]==plan["after"]
        assert staged["manifest"]["parent"]["after"]["episode"]=="practice-7"
        assert all(m["changed"]>0 for m in staged["manifest"]["metrics"].values())
        assert _source(p,"s")==before
        c=GraphNativeCore(tmp_path/"child",expected_sha256=staged["material_sha256"],count=3)
        p=p.extend("s",[c],expected_sha=_hash(p.spec))
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==heads and p._head("s",c.id,"")[1]==0
        with pytest.raises(ContractError):stage_request(p,plan,rid,tmp_path/"stale")
        fresh={**opt,"after_episode":"unrelated"}
        assert not plan_generation(p,"s",**fresh,full_graph=True)["chosen"]
        for i in range(8):run(p,f"child-{i}",i+8)
        next=plan_generation(p,"s",**fresh,full_graph=True)
        assert set(next["graph_experienced"])=={"parent",c.id}
        assert len(next["chosen"])==1 and {r["requester"] for r in next["requests"]}=={"parent",c.id}
    finally:db.close()
