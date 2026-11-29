"""Label-free impulse fit, exact reload and population identity binding."""
import math
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.fragment_adapters import FrozenPrefix
from vibeweights.latent_impulse import LatentImpulse,fit_impulse
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from test_qwen3_a0 import snapshot,build


def test_impulse_label_free_reload_and_session_binding(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root);store=FragmentStore(root)
    source=FrozenPrefix(store,1,pooling='token-l2-mean-v1')
    training=[[7,8],[9,10],[11,12],[13,14],[7,10,12],[9,8,14]]
    out=tmp_path/'impulse'
    m=fit_impulse(source,training,output=out,rank=3)
    assert m['width']==4 and m['training_cases']==6
    impulse=LatentImpulse(source,out)
    a=impulse.encode([7,9]);b=impulse.encode([8,10])
    assert len(a)==4 and a[0]==.5 and abs(sum(v*v for v in a)-1)<1e-6 and a!=b
    assert a==LatentImpulse(FrozenPrefix(store,1,pooling='token-l2-mean-v1'),out).encode([7,9])
    with pytest.raises(ContractError,match='manifest/source'):LatentImpulse(FrozenPrefix(store,2),out)
    path=tmp_path/'social.sqlite';db=Cooperation(path)
    try:
        p=SocialPopulation(db,[AffineSocialCore('a',[[1.]],[0.])],width=4,
                           impulse_source_sha256=impulse.sha256)
        def run(pop,ep):return pop.run('s',ep,a,[1.],lambda v:(v==(1.,),1.),
                                      oracle_id='test',all_active=True)
        old=run(p,'first')
        assert old['verified'] and p.spec['impulse_source_sha256']==impulse.sha256
        with pytest.raises(ContractError,match='population changed'):
            run(SocialPopulation(db,[AffineSocialCore('a',[[1.]],[0.])],width=4,
                impulse_source_sha256='0'*64),'different')
        grown=p.extend('s',[AffineSocialCore('b',[[0.]],[0.])],expected_sha=_hash(p.spec),allow_reference=True)
        assert grown.spec['impulse_source_sha256']==impulse.sha256
        assert run(grown,'first')['historical']
    finally:db.close()
    impulse.t['center'][0]+=1
    with pytest.raises(ContractError,match='impulse changed'):impulse.encode([7,9])
