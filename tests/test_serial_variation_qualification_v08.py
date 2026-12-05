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
