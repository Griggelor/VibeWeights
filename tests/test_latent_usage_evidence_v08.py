"""Latent history derives joint evidence without hardcoded goal coordinates."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_social_ports import pack_tokens,unpack_tokens
from vibeweights.usage_adapters import collect_usage,validate_usage
from vibeweights.local_learning import _window


class Core:
    def __init__(self,port):
        self.port=port;self.id=f'peer-{port}';self.output_width=2
        self.artifact_sha256=_hash({'test-latent-port':port})
    def contribute(self,payload):
        sign=1. if unpack_tokens(payload)[self.port][0]==9 else -1.
        return (sign,0.) if self.port==0 else (0.,.25*sign)


def test_source_bound_latent_history_and_legacy_refusal():
    db=Cooperation()
    try:
        p=SocialPopulation(db,[Core(0),Core(1)],width=4,impulse_source_sha256='1'*64)
        ids=[]
        for i,(x,y) in enumerate([([7],0),([7,7],0),([9],1),([9,9],1)]):
            ep=f'joint-{i}';ids.append(ep);sign=2*y-1;target=(float(sign),.25*sign)
            def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2)
            assert p.run('s',ep,[.5,.5,.5,.5],pack_tokens(x,x),oracle,
                         oracle_id='o',all_active=True,learn=False)['verified']
        # A genuinely verified single-port release is not joint evidence.
        p.run('s','single',[.5,.5,.5,.5],pack_tokens([7],[7]),
              lambda v:(v in ((-1.,0.),(0.,-.25)),1. if v in ((-1.,0.),(0.,-.25)) else 0.),
              oracle_id='o',shots=1,learn=False)
        cases,proof=collect_usage(db,'s',ids,port=0,oracle_id='o')
        assert [y for _,y in cases]==[0,0,1,1]
        assert proof['impulse_source_sha256']=='1'*64 and validate_usage(db,proof)==cases
        eligible,counts=_window(db,'s','o',64)
        assert [v[0] for v in eligible]==ids and counts['other_impulse']==1
        with pytest.raises(ContractError,match='verified joint'):
            collect_usage(db,'s',ids[:3]+['single'],port=0,oracle_id='o')
        legacy=SocialPopulation(db,[Core(0),Core(1)],width=4)
        legacy.run('legacy','joint',[.5,.5,.5,.5],pack_tokens([7],[7]),
                   lambda v:(True,1.),oracle_id='o',all_active=True)
        with pytest.raises(ContractError,match='population integrity'):
            collect_usage(db,'legacy',['joint','a','b','c'],port=0,oracle_id='o')
        bad={**proof,'impulse_source_sha256':'2'*64}
        with pytest.raises(ContractError,match='evidence changed'):validate_usage(db,bad)
    finally:db.close()
