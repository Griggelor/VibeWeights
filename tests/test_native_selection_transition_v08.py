"""Actual independent DIRECT graph owners and real guarded selection."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_weights import stage
from vibeweights.reachability_protocol import encode,bfs_oracle,closure_oracle
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_buffer_budget import exact_test_budget as buffer_budget
from vibeweights.native_selection_budget import evaluate_native_selection
from vibeweights.native_selection_transition import authorize_native_transition
from vibeweights.native_resources import prepare_native_resources,plan_native_resources
from vibeweights.social_selection import _source,evaluate_selection
from vibeweights.qwen3_fragments import _hash


def test_native_archive_authorization_checks_projected_cap_before_event(tmp_path):
    cores=[GraphNativeCore(tmp_path/name,expected_sha256=stage(tmp_path/name,id=name),count=3)
           for name in ("g","h")]
    g,h=cores;assert g.artifact_sha256!=h.artifact_sha256
    db=Cooperation();calls=[]
    def case(i):
        edges=[(1,2)] if i&2 else []
        if i&4:edges.append((2,3))
        if i&8:edges.append((3,1))
        if i&1:edges.extend([(0,1),(1,4)])
        else:edges.append((0,2))
        p=encode(5,edges,0,4);y=bfs_oracle(p);assert y==closure_oracle(p)
        target=(float(2*y-1),0.,0.)
        def oracle(v):
            calls.append(v)
            return v==target,1. if v==target else 0. if v==(0.,0.,0.) else -1.
        return {"family":"reachable" if y else "unreachable","impulse":[1.],
            "payload":pack_ports([graph_part(p),[99],[99]]),"oracle":oracle,"oracle_id":"held","seed":i}
    try:
        pop=SocialPopulation(db,cores,width=1,credit_policy="isolated-activation-v2",
            self_credit_policy="directional-v1",reference_abi="signed-binary-multiport-v1",
            experimental_policy="blind-fragment-v1",impulse_source_sha256=_hash(["native-transition-regression"]))
        # Forced diagnostic exposure is a technical fixture only. Both
        # exact proposals independently receive positive isolated credit.
        for i in range(8):
            c=case(i);rr=pop.run("s",f"train-{i}",c["impulse"],c["payload"],c["oracle"],oracle_id="train",
                all_active=True,recall=False,proposal_policy="exact-alternatives-v1")
            assert rr["verified"]
        held=[case(i) for i in range(8,16)]
        w=exact_test_budget(pop,held[0]["payload"],["g","h"])
        b=buffer_budget(pop,held[0]["payload"],["g","h"])
        one=g.required_weight_bytes;cap=one+h.required_weight_bytes
        opts=dict(dependencies_clear=True,proposal_policy="exact-alternatives-v1",recall=False)
        old=evaluate_selection(pop,"s","h",held,**opts)
        assert old["proposed"]=="ARCHIVED"
        before=_source(pop,"s");n=len(calls)
        with pytest.raises(ContractError,match="requires guarded evidence"):
            authorize_native_transition(pop,"s",old["id"],expected_revision=0,weight_budget_bytes=one)
        assert _source(pop,"s")==before and len(calls)==n
        report=evaluate_native_selection(pop,"s","h",held,**opts,weight_budget_bytes=cap,work_budget=w,buffer_budget=b)["report"]
        assert report["proposed"]=="ARCHIVED" and report["metrics"]["distinct_evaluated_inputs"]==8
        assert all(v["included_verified"]==v["excluded_verified"]==4 for v in report["families"].values())
        n=len(calls)
        with pytest.raises(ContractError,match="projected weight budget exceeded"):
            authorize_native_transition(pop,"s",report["id"],expected_revision=0,weight_budget_bytes=one-1)
        assert _source(pop,"s")==before and len(calls)==n and h.resident_weight_bytes()==h.required_weight_bytes
        result=authorize_native_transition(pop,"s",report["id"],expected_revision=0,weight_budget_bytes=one)
        assert result["projected_required_bytes"]==one and result["resident_before_bytes"]==cap
        assert result["requires_prepare"] and result["state"]["archived"]==["h"] and len(calls)==n
        assert h.resident_weight_bytes()==h.required_weight_bytes
        prepare_native_resources(pop,"s",budgets={"cpu":one})
        assert h.resident_weight_bytes()==0 and g.resident_weight_bytes()==one
        assert plan_native_resources(pop,"s")["devices"]["cpu"]=={"required_bytes":one,"resident_bytes":one}
        with pytest.raises(ContractError,match="stale evidence"):
            authorize_native_transition(pop,"s",report["id"],expected_revision=0,weight_budget_bytes=one)
        # Actual cold target can be tested only with its additional budget;
        # identical competence cannot justify reactivation.
        with pytest.raises(ContractError,match="weight budget exceeded"):
            evaluate_native_selection(pop,"s","h",held,**opts,weight_budget_bytes=one,work_budget=w,buffer_budget=b)
        again=evaluate_native_selection(pop,"s","h",held,**opts,weight_budget_bytes=cap,work_budget=w,buffer_budget=b)
        assert again["temporary_owner"]=="h" and again["report"]["proposed"]=="ARCHIVED"
        assert h.resident_weight_bytes()==0 and again["residency_restored"]
    finally:db.close()
