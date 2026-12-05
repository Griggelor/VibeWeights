from vibeweights.serial_variation_qualification import summarize,ARMS


def test_negative_retention_preserved_not_admitted():
    def arm(state,output):
        return {"state":state,"outputs":{"a":output},"native_forwards":4,"bridge_calls":3}
    row={"family":"f","expected_state":[1,0],"expected_outputs":{"a":1.},
        "arms":{"parent":arm([1,0],1.),"clone":arm([1,0],1.),"mutation":arm([0,0],-1.)}}
    result=summarize([row],["a"])
    assert result["clone_reproduced"] and not result["mutation_retains_all_families"]
    assert result["disposition"]=="REJECT_RETENTION_LOSS" and not result["admitted"]
    assert not result["new_competence_claim"]


def test_identical_retention_is_not_new_competence():
    arm={"state":[1,0],"outputs":{"a":1.},"native_forwards":4,"bridge_calls":3}
    row={"family":"f","expected_state":[1,0],"expected_outputs":{"a":1.},"arms":dict.fromkeys(ARMS,arm)}
    result=summarize([row],["a"])
    assert result["mutation_retains_all_families"] and result["cases_with_receiver_gain"]==0
    assert not result["admitted"] and not result["new_competence_claim"]


def test_qualification_preparation_disables_ambient_inference_mode(monkeypatch):
    import torch
    import pytest
    from vibeweights import serial_variation_qualification as q
    class ReachedPreparation(Exception):pass
    def plan(*args,**kwargs):
        assert not torch.is_inference_mode_enabled()
        assert not torch.is_grad_enabled()
        x=torch.zeros(1)
        v=x._version
        x.add_(1)
        assert x._version==v+1
        raise ReachedPreparation()
    monkeypatch.setattr(q,"plan_variation",plan)
    with torch.inference_mode(),pytest.raises(ReachedPreparation):
        q.qualify_variation(None,{"session":"s","checkpoint":"p","authorization_sha256":"a",
            "seed":1,"max_births":1},None,None,None,[],weight_budget_bytes=1,forward_budget=1)
