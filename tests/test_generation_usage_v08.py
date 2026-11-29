"""Only verified positive contributions by later experts can support generation learning."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_social_ports import pack_tokens
from vibeweights.local_learning import _window
from vibeweights.qwen3_fragments import _hash
from vibeweights.usage_adapters import collect_usage,validate_usage

def test_generation_window_requires_actual_positive_new_contribution():
    db=Cooperation()
    try:
        # Fixed valid two-port output, old parents initially provide both.
        a=AffineSocialCore('a',[[0.]*4,[0.]*4],[1.,0.])
        b=AffineSocialCore('b',[[0.]*4,[0.]*4],[0.,.25])
        # New expert provides -1 for first token=2, +1 for first token=1.
        c=AffineSocialCore('c',[[0.,-2.,0.,0.],[0.]*4],[3.,0.])
        p=SocialPopulation(db,[a,b],width=3,credit_policy='isolated-activation-v2')
        def run(pop,ep,token,target,**kw):
            def oracle(v):return v==target,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,target))/2)
            return pop.run('s',ep,[0.,0.,1.],pack_tokens([token],[1]),oracle,oracle_id='test',**kw)
        # Train and persist verified genesis receipts, then neutral additive revision.
        for n in range(10):run(p,f'old-{n}',1,(1.,.25),all_active=True)
        parent=_hash(p.spec)
        with pytest.raises(ContractError,match='generation parent'):
            _window(db,'s','test',1024,generation_parent_sha=parent)
        grown=p.extend('s',[c],expected_sha=parent,allow_reference=True)
        old=run(grown,'later-old-only',1,(1.,.25),learn=False)
        assert old['verified'] and 'c' not in old['members']
        # A nonverified shot is never evidence.
        bad=run(grown,'bad',1,(1.,.25),all_active=True,learn=False)
        assert not bad['verified']
        eligible,counts=_window(db,'s','test',1024,generation_parent_sha=parent)
        assert eligible==[] and counts['outside_generation']>=1
        # Separate reference population: a newly added core helps
        # a verified group with a genuine complementary output.
        p=SocialPopulation(db,[a],width=3,credit_policy='isolated-activation-v2')
        p.run('t','genesis',[0.,0.,1.],pack_tokens([1],[1]),lambda v:(v==(1.,0.),1.),
              oracle_id='test',all_active=True)
        boundary=_hash(p.spec)
        grown=p.extend('t',[b],expected_sha=boundary,allow_reference=True)
        r=grown.run('t','joint',[0.,0.,1.],pack_tokens([2],[1]),
            lambda v:(v==(1.,.25),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,.25)))/2)),
            oracle_id='test',all_active=True,learn=False)
        assert r['verified'] and r['marginal']['b']>0
        eligible,counts=_window(db,'t','test',1024,generation_parent_sha=boundary)
        assert [x[0] for x in eligible]==['joint'] and counts['eligible']==1
        with pytest.raises(ContractError,match='generation parent'):
            _window(db,'t','test',1024,generation_parent_sha='0'*64)
    finally:db.close()
