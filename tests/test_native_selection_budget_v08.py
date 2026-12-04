"""Real graph material, frozen actual interventions, conservative caps."""
import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_weights import stage
from vibeweights.reachability_protocol import encode,bfs_oracle,closure_oracle
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_buffer_budget import exact_test_budget as buffer_budget,GRAPH_WORKSPACE
from vibeweights.native_selection_budget import evaluate_native_selection
from vibeweights.social_selection import _source,evaluate_selection,apply_selection
from vibeweights.qwen3_fragments import _hash


def test_native_selection_caps_and_frozen_actual_graph(tmp_path):
    root=tmp_path/"g";pin=stage(root,id="g")
    core=GraphNativeCore(root,expected_sha256=pin,count=3)
    db=Cooperation();calls=[]
    def case(i):
        # Distinct exact canonical inputs for this regression. Independent
        # BFS+closure, four positive and four negative held in two families.
        edges=[(1,2)] if i&2 else []
        if i&4:edges.append((2,3))
        if i&8:edges.append((3,1))
        if i&1:edges.extend([(0,1),(1,4)])
        else:edges.append((0,2))
        p=encode(5,edges,0,4)
        y=bfs_oracle(p);assert y==closure_oracle(p)
        target=(float(2*y-1),0.,0.)
        def oracle(v):
            calls.append(v)
            return v==target,1. if v==target else 0. if v==(0.,0.,0.) else -1.
        return {"family":"reachable" if y else "unreachable","impulse":[1.],
            "payload":pack_ports([graph_part(p),[99],[99]]),"oracle":oracle,"oracle_id":"held","seed":i}
    try:
        pop=SocialPopulation(db,[core],width=1,credit_policy="isolated-activation-v2",
            self_credit_policy="directional-v1",reference_abi="signed-binary-multiport-v1",
            experimental_policy="blind-fragment-v1",impulse_source_sha256=_hash(["selection-regression"]))
        for i in range(8):
            c=case(i);r=pop.run("s",f"train-{i}",c["impulse"],c["payload"],c["oracle"],oracle_id="train",
                all_active=True,recall=False)
            assert r["verified"]
        held=[case(i) for i in range(8,16)]
        w=exact_test_budget(pop,held[0]["payload"],["g"])
        b=buffer_budget(pop,held[0]["payload"],["g"])
        cap=core.required_weight_bytes;before=_source(pop,"s");n=len(calls)
        opts=dict(dependencies_clear=True,weight_budget_bytes=cap,work_budget=w,buffer_budget=b,
            proposal_policy="additive-v1",recall=False)
        for override in ({"weight_budget_bytes":cap-1},{"work_budget":{**w,"core_calls":0}}):
            with pytest.raises(ContractError,match="budget exceeded"):
                evaluate_native_selection(pop,"s","g",held,**{**opts,**override})
            assert _source(pop,"s")==before and len(calls)==n and core.resident_weight_bytes()==cap
        small=copy.deepcopy(b);small["devices"]["cpu"][GRAPH_WORKSPACE]-=1
        with pytest.raises(ContractError,match="budget exceeded"):
            evaluate_native_selection(pop,"s","g",held,**{**opts,"buffer_budget":small})
        assert _source(pop,"s")==before and len(calls)==n
        with pytest.raises(ContractError,match="both native budgets"):
            evaluate_selection(pop,"s","g",held,dependencies_clear=True,native_work_budget=w)
        result=evaluate_native_selection(pop,"s","g",held,**opts);report=result["report"]
        assert result["diagnostic_owned_bytes"]==cap and result["temporary_owner"] is None
        assert result["residency_restored"] and _source(pop,"s")==before
        assert report["native_budgets"]=={"work":w,"buffers":b} and report["proposed"]=="ACTIVE"
        assert sum(x["regressions"] for x in report["families"].values())==8
        for row in report["pairs"]:
            for arm,owners in (("included",["g"]),("excluded",[])):
                rr=row[arm]["receipt"]
                assert rr["native_work_budget"]["owners"]==rr["native_buffer_budget"]["owners"]==owners
                assert not rr["updates"] and rr["verified"]==(arm=="included")
        with pytest.raises(ContractError,match="no transition"):
            apply_selection(pop,"s",report["id"],expected_revision=0)
        core.release_weights()
        with pytest.raises(ContractError,match="explicit retained preparation"):
            evaluate_native_selection(pop,"s","g",held,**opts)
        assert core.resident_weight_bytes()==0 and _source(pop,"s")==before
    finally:db.close()
