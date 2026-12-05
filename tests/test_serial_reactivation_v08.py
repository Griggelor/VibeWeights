import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_reactivation import _policy,POLICY,GATES


def evidence():
    return {"conditional_resilience_pass":True,"reactivation_authorized":False,
        "gates":dict.fromkeys(GATES,True),"additional_owned_bytes":197920,
        "total":{"recoveries":16,"causal_recoveries":16,"baseline_failures":0,"normal_losses":0,
            "restored_stress_failures":0,"stress_losses":0,"normal_extra_forwards":96,"normal_extra_steps":128},
        "families":{"one":{"recoveries":8},"two":{"recoveries":8}}}


def policy():
    return {"contract":POLICY,"owner":"a","unavailable_owner":"b","reason":"reserve-for-partner-unavailability",
        "max_additional_owned_bytes":197920,"max_normal_extra_forwards":96,"max_normal_extra_steps":128,
        "host_policy_sha256":"a"*64}


def test_explicit_reserve_policy_not_automatic_utility_authority():
    _policy(policy(),"a","b",evidence())
    with pytest.raises(ContractError,match="explicit availability policy"):
        _policy({**policy(),"unavailable_owner":"z"},"a","b",evidence())
    for k in ("max_additional_owned_bytes","max_normal_extra_forwards","max_normal_extra_steps"):
        p=policy();p[k]-=1
        with pytest.raises(ContractError,match="explicit cost approval"):_policy(p,"a","b",evidence())
    for k in ("conditional_resilience_pass","reactivation_authorized"):
        e=evidence();e[k]=not e[k]
        with pytest.raises(ContractError,match="positive independent utility"):_policy(policy(),"a","b",e)
    e=evidence();e["gates"]["causal_gain"]=False
    with pytest.raises(ContractError,match="positive independent utility"):_policy(policy(),"a","b",e)
