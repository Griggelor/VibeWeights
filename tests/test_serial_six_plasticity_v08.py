import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.serial_six_plasticity import schedule_for,step_record,MUTABLE,MAX_SEGMENT,STEP
from vibeweights.qwen3_fragments import _hash

def test_paired_schedule_and_frozen_control():
    rows=[{"episode":f"e{i}","payload":[24,i],"seed":i} for i in range(MAX_SEGMENT)]
    a,b=schedule_for(rows,"plastic"),schedule_for(rows,"frozen")
    assert sum(x["learn"] for x in a)==104 and not any(x["learn"] for x in b)
    assert [{**x,"learn":False} for x in a]==b
    with pytest.raises(ContractError):schedule_for(rows[:-1],"plastic")

def test_actual_two_owner_fp32_step_preserves_imported_ancestry():
    for o in MUTABLE:
        base=(tuple([.75]+[0.]*31),76,"1"*64,"imported")
        grant={"session":"test","mutable_owners":list(MUTABLE)}
        row,u,h=step_record(grant,"2"*64,"3"*64,"e0",(o,""),base,base,[1.]+[0.]*31,1.)
        assert row["previous_sha256"]==base[2] and row["base_origin"]==base[3]
        assert h[1]==77 and h[2]==_hash(row)==u["sha256"] and h[3]==STEP
        assert h[0][0]==float(torch.tensor(.75,dtype=torch.float32)+.15*(1.-.75))
    with pytest.raises(ContractError):
        step_record({"session":"test","mutable_owners":[]},"2"*64,"3"*64,"e0",("learned",""),base,base,[1.]+[0.]*31,1.)
