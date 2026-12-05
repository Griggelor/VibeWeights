import pytest
from types import SimpleNamespace
from vibeweights.abi import ContractError
from vibeweights.social_serial import subsets,ASSIMILATION_POLICY
from vibeweights.serial_assimilation import independent_activation,require_prepared
from vibeweights.social_revisions import additive,_decode
from vibeweights.qwen3_fragments import _hash
import json


def test_five_peer_complete_interventions_not_legacy_relaxation():
    assert len(subsets("abcde",limit=5))==32
    with pytest.raises(ContractError):subsets("abcde",limit=4)
    assert len(subsets("abcd",limit=4))==16


def test_solo_competence_and_failed_nonzero_are_local_feedback():
    pairs={"a":0.,"b":1.,"c":0.,"d":0.}
    def result(v,ok=False):return {"candidate":[v],"assessment":{"verified":ok}}
    solo={("a",):result(1.,True),("b",):result(-1.),("c",):result(-1.),("d",):result(0.)}
    assert independent_activation(pairs,{"a":True,"b":False,"c":False,"d":False},solo)=={
        "a":1.,"b":1.,"c":-1.,"d":0.}


def test_experimental_revision_is_not_generic_growth_or_unprepared_run():
    spec={"contract":"social-episodes-v1","width":32,"output_width":1,"credit_policy":ASSIMILATION_POLICY,
        "impulse_source_sha256":"a"*64,"cores":{k:"b"*64 for k in "abcd"}}
    grown={**spec,"cores":{**spec["cores"],"e":"c"*64}}
    assert _decode(json.dumps(spec),_hash(spec))==spec and _decode(json.dumps(grown),_hash(grown))==grown
    assert not additive(spec,grown)
    with pytest.raises(ContractError,match="prepared experiment"):
        require_prepared(SimpleNamespace(),"s","o",{},False,0,0,False,None,None)


def test_practice_cannot_resume_after_frozen_evaluation():
    from vibeweights.serial_assimilation import AssimilationExperiment
    x=AssimilationExperiment.__new__(AssimilationExperiment)
    x.grant={"closed":False,"running":False,"frozen":True}
    with pytest.raises(ContractError,match="cannot resume practice"):
        x.run("episode",[98,1],lambda v:(False,0.),practice=True)


def test_full_five_peer_planner_reserves_receiver_work_in_all_subsets():
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    try:
        from probe_graph_serial_assimilation import PER,preflight_full_group,check_actual_native
        from vibeweights.social_serial import _cost,plan
        from vibeweights.reachability_protocol import encode
        p=[21,*encode(4,[(0,1)],0,3)]
        peers={k:SimpleNamespace(cost=lambda p,n=n:_cost(native=n))
            for k,n in {"g":1,"a":2,"b":2,"z":2,"learned":0}.items()}
        pop=SimpleNamespace(credit_policy=ASSIMILATION_POLICY,cores=peers)
        _,aggregate=plan(pop,p,list(peers))
        assert aggregate["subsets"]==32 and aggregate["owner_steps"]==80 and aggregate["native_forwards"]==112
        assert PER["native_forwards"]==112
        assert preflight_full_group(pop,[{"payload":p}])==aggregate
        check_actual_native({"native_forwards":80})
        with pytest.raises(ContractError,match="original actual native work cap"):
            check_actual_native({"native_forwards":81})
    finally:sys.path.pop(0)
