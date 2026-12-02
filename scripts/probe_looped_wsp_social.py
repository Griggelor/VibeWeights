"""Actual pinned constructed core, all ports, explicit experimental admission."""
import argparse
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import _source
from vibeweights.logical_workload import measure
from vibeweights.qwen3_fragments import _hash

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument('--device',default=None)
    a=parser.parse_args()
    core=LoopedPortCore("r",LoopedParityCore(a.source,device=a.device),count=3,alphabet=(11,12),transport_sha256="1"*64)
    x=pack_ports([[11,12],[12,12,11],[99]])
    assert core.contribute(x)==(1.,-1.,0.)
    assert core.contribute(pack_ports([[99],[11],[12]]))==(0.,-1.,1.)
    assert core.contribute(pack_ports([[99],[98],[97]]))==(0.,0.,0.)
    identity=core.artifact_sha256
    before=core._kernel.parameter_bytes()
    core._kernel.release_weights();core._kernel.release_weights()
    assert before>0 and core._kernel.parameter_bytes()==0
    assert core.contribute(x)==(1.,-1.,0.)
    assert core.artifact_sha256==identity and core._kernel.parameter_bytes()==before
    print("RESIDENCY PASS: owned bytes",before,0,core._kernel.parameter_bytes(),core._kernel.backend)
    db=Cooperation()
    try:
        # Fixed affine core only in the technical admission smoke test.
        zero=AffineSocialCore("base",[[0.]*len(x)]*3,[0.]*3)
        opts=dict(width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="2"*64,
                  reference_abi="signed-binary-multiport-v1")
        try:SocialPopulation(db,[core],**opts)
        except ContractError:pass
        else:raise ContractError("constructed core admitted outside experiment")
        p=SocialPopulation(db,[zero],experimental_policy="blind-fragment-v1",**opts)
        oracle=lambda v:(v==(1.,-1.,0.),1. if v==(1.,-1.,0.) else -1.)
        p.run("s","genesis",[1.],x,oracle,oracle_id="test",all_active=True)
        old=_source(p,"s")
        p=p.extend("s",[core],expected_sha=_hash(p.spec))
        state=_source(p,"s")
        assert state["heads_sha256"]==old["heads_sha256"]
        assert db.db.execute("SELECT COUNT(*) FROM social_heads_v1 WHERE owner='r' OR peer='r'").fetchone()[0]==0
        row=p.run("s","check",[1.],x,oracle,oracle_id="test",all_active=True,learn=False)
        assert row["verified"] and row["marginal"]["r"]>0
        work=measure(p,row)
        assert work["native"][core._kernel.provenance["weights_sha256"]]["token_block_visits"]==18
        assert work["native"][core._kernel.provenance["weights_sha256"]]["causal_pair_block_visits"]==42
        assert _source(p,"s")["heads_sha256"]==state["heads_sha256"]
        core._kernel.assert_live()
        print("PASS: pinned core, uniform ports, numeric abstention, neutral admission, recurrent workload",
              core._kernel.backend,str(core._kernel.device),core._kernel.parameter_bytes())
    finally:db.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
