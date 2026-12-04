import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial_consent import rank,pair_credit,verify_decisions
from vibeweights.serial_workspace import SerialWorkspace,WorkspaceLimits
import torch


def test_local_rank_not_fixed_order_and_historical_pin():
    ws=SerialWorkspace(session="s",episode="e",attempt="a",population_sha256="1"*64,payload_sha256="2"*64,
        owners={"g":"3"*64,"a":"4"*64,"z":"5"*64},eligible=["a","g","z"],limits=WorkspaceLimits(offers=1,requests=2,events=5,width=2,published_bytes=8))
    req={k:ws.request(k,port="p",space="typed",revision=1,width=2) for k in ("a","z")}
    o=ws.publish("g",port="p",space="typed",revision=1,width=2,validity="VALID",value=torch.zeros(2))
    candidates=rank([{"request":req[k],"peer":k,"score":s} for k,s in (("a",-1.),("z",1.))])
    assert candidates[0]["peer"]=="z"
    ws.grant("g",o,req["z"]);ws.consume("z",o,req["z"])
    d={"owner":"g","offer":o,"candidates":candidates,"chosen":candidates[0]}
    record=ws.finish();verify_decisions([d],record)
    with pytest.raises(ContractError):verify_decisions([{**d,"chosen":candidates[1]}],record)


def test_pair_credit_separates_redundant_and_harmful():
    def row(peer,verified,utility):
        return {"assessment":{"verified":verified,"utility":utility},"consent":[
            {"owner":"g","chosen":{"peer":peer}}]}
    rows={("a","g"):row("a",True,1.),("g","z"):row("z",True,1.),
        ("a","z"):{"consent":[],"assessment":{"verified":False,"utility":0.}}}
    empty={"verified":False,"utility":0.}
    assert pair_credit(None,("a","g","z"),rows,empty)=={"g":{"a":1.,"z":1.}}
    rows["g","z"]=row("z",False,-1.)
    assert pair_credit(None,("a","g","z"),rows,empty)=={"g":{"a":1.,"z":-1.}}
