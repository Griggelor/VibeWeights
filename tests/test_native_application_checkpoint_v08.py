"""Persistent boundary and replay with a real SQLite close/reopen."""
import pytest
from vibeweights import native_application as module
from vibeweights.native_application_checkpoint import save_native_checkpoint,restore_native_checkpoint
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import _source
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_buffer_budget import exact_test_budget as buffers
from vibeweights.native_work_budget import exact_test_budget as work

class Core(AffineSocialCore):
    def __init__(self,id="a"):
        super().__init__(id,[[0.]*6]*3,[1.,0.,0.]);self.calls=0
    def named_buffer_requirements(self,payload):return {"device":"cpu","boundaries":[]}
    def contribute(self,payload):self.calls+=1;return super().contribute(payload)

def test_restart_checkpoint(tmp_path,monkeypatch):
    file=tmp_path/"app.sqlite";resident=[128];calls=[]
    parts=[[1],[2],[3]];payload=pack_ports(parts)
    def oracle(v):calls.append(v);return v==(1.,0.,0.),float(v==(1.,0.,0.))
    def plan(pop,session):
        return {"source":_source(pop,session),"active_unmanaged":[],"unmanaged":[],
                "devices":{"cpu":{"resident_bytes":resident[0],"required_bytes":128}},
                "groups":[{"owners":["a"],"required_bytes":128,"resident_bytes":resident[0]}]}
    def prepare(pop,session,*,budgets):resident[0]=128;return {"status":"PREPARED"}
    monkeypatch.setattr(module,"plan_native_resources",plan)
    monkeypatch.setattr(module,"prepare_native_resources",prepare)
    db=Cooperation(file)
    try:
        core=Core();p=SocialPopulation(db,[core],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        p.run("s","init",[1.],payload,oracle,oracle_id="test",all_active=True,learn=False)
        app=module.NativeApplication(p,"s",oracle=oracle,oracle_id="test",weight_budgets={"cpu":128},
            work_budget=work(p,payload,["a"]),buffer_budget=buffers(p,payload,["a"]),diagnostic_all_active=True)
        result=app.run("saved",[1.],parts)
        assert result["verified"] and result["output"]==[1.,0.,0.]
        sha=save_native_checkpoint(app,verifier_sha256="2"*64)
        assert sha==save_native_checkpoint(app,verifier_sha256="2"*64)
    finally:db.close()
    resident[0]=0;db=Cooperation(file);core=Core()
    try:
        def restore(digest=sha,verifier="2"*64,cs=(core,)):
            return restore_native_checkpoint(db,"s",digest,cores=cs,oracle=oracle,oracle_id="test",verifier_sha256=verifier)
        before=len(calls)
        with pytest.raises(ContractError,match="verifier"):restore(verifier="3"*64)
        with pytest.raises(ContractError,match="core binding"):restore(cs=(Core("other"),))
        app=restore()
        with pytest.raises(ContractError,match="preparation required"):app.run("saved",[1.],parts)
        assert core.calls==0 and len(calls)==before
        app.prepare()
        assert app.run("saved",[1.],parts)=={**result,"historical":True}
        assert core.calls==0 and len(calls)==before
        app.run("new",[1.],parts)
        with pytest.raises(ContractError,match="stale journal"):restore()
        sha2=save_native_checkpoint(app,verifier_sha256="2"*64)
        assert sha2!=sha
        with db.db:db.db.execute("UPDATE native_application_checkpoints_v1 SET record='{}' WHERE sha=?",(sha2,))
        with pytest.raises(ContractError,match="identity"):restore(digest=sha2)
    finally:db.close()
