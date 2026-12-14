import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import TextPeer,POLICY
from vibeweights.social_native_maturation import targets,CONTRACT
from vibeweights.social_head_replay import STRATIFIED_POLICY
from vibeweights.dialogue_learning import pin
from vibeweights.qwen3_fragments import _hash
from test_social_native_text_v08 import Peer,B

def a(v,u):return dict(verified=v,utility=u)
def test_verified_harm_overrides_solo_and_complement_does_not_need_solo():
    r=targets(a(False,-1.),{'a':a(True,1.),'b':a(True,1.)},a(False,0.),
              {'a':a(True,1.),'b':a(True,1.)})
    assert all(x['target']==-1. and x['solo_target']==1. for x in r['activation'].values())
    r=targets(a(True,1.),{'a':a(False,0.),'b':a(False,0.)},a(False,0.),
              {'a':a(False,.8),'b':a(False,.8)})
    assert all(x['target']==1. and not x['independent'] for x in r['activation'].values())
    r=targets(a(True,1.),{'a':a(True,1.),'b':a(True,1.)},a(False,0.),
              {'a':a(True,1.),'b':a(True,1.)})
    assert all(x['target']==1. and x['verified_redundant'] for x in r['activation'].values())
    r=targets(a(False,.8),{'a':a(False,0.)},a(False,0.),{'a':a(False,.8)})
    assert r['activation']['a']['target']==0.
    assert not targets(a(False,0.),{},a(False,0.),{})['activation']

class SpecializingPeer(TextPeer):
    def __init__(self,id):
        self.id=id;self.artifact_sha256=pin(['synthetic-maturation',id]);self.calls=[]
    def assert_live(self):pass
    def propose_text(self,q,limit):
        self.calls.append(q)
        text=('rule' if self.id=='child' else 'unknown') if q.startswith('law') else ('rule' if self.id=='child' else 'fact')
        return dict(text=text,tokens=[1],terminated=True,prefix_sha256=pin(q),prefix_tokens=1)
def oracle(expected):
    def assess(values):
        ok=expected in values and all(v in (expected,'unknown') for v in values)
        return ok,1. if ok else -1. if any(v not in (expected,'unknown') for v in values) else 0.
    return assess
@pytest.mark.parametrize('head',['online-sgd-v1',STRATIFIED_POLICY])
def test_additive_birth_and_local_learning_without_core_changes(head):
    c=Cooperation()
    try:
        p=SpecializingPeer('parent');q=SpecializingPeer('child')
        z=SocialPopulation(c,[p],width=2,credit_policy=POLICY,impulse_source_sha256='a'*64,head_policy=head)
        budget={**B,'causal_social_credit':1}
        def run(pop,e,x,question,expected,**kw):
            return pop.run('s',e,x,question,oracle(expected),oracle_id='fixture',text_budget=budget,**kw)
        run(z,'initial',[0.,1.],'fact warmup','fact',all_active=True)
        old=z._head('s','parent','')[1:]
        z=z.extend('s',[q],expected_sha=_hash(z.spec),allow_reference=True)
        assert z._head('s','parent','')[1:]==old and z._head('s','child','')[1]==0
        # Both are exposed prospectively, not assigned by a competence router.
        for i in range(5):
            r=run(z,'law-'+str(i),[1.,0.],'law training '+str(i),'rule',all_active=True)
            assert r['native_text']['social_maturation']['activation']['child']['target']==1.
            r=run(z,'fact-'+str(i),[0.,1.],'fact training '+str(i),'fact',all_active=True)
            assert r['native_text']['social_maturation']['activation']['child']['target']==-1.
        heads={k:z._head('s',k,'')[1:] for k in z.cores}
        law=run(z,'held-law',[1.,0.],'law unseen','rule',learn=False)
        fact=run(z,'held-fact',[0.,1.],'fact unseen','fact',learn=False)
        assert law['members']==['child'] and fact['members']==['parent']
        assert law['verified'] and fact['verified'] and not law['updates'] and not fact['updates']
        assert heads=={k:z._head('s',k,'')[1:] for k in z.cores}
        assert run(z,'held-fact',[0.,1.],'fact unseen','fact',learn=False)['historical']
        with pytest.raises(ContractError):
            z.run('s','held-fact',[0.,1.],'fact unseen',oracle('fact'),oracle_id='fixture',text_budget=B,learn=False)
        # A low-scoring child still receives a bounded random exploration.
        shot=run(z,'shot',[0.,1.],'fact exploration','fact',shots=1,learn=False)
        assert shot['shot_ids']==['child'] and not shot['verified'] and not shot['updates']
    finally:c.close()

def test_actual_native_text_protocol_negative_group_effect_overrides_solo():
    c=Cooperation()
    try:
        z=SocialPopulation(c,[Peer('a','first'),Peer('b','second')],width=1,credit_policy=POLICY,impulse_source_sha256='b'*64)
        def oracle(values):return len(values)==1,1. if len(values)==1 else -1. if values else 0.
        r=z.run('s','e',[1.],'Two incompatible valid proposals?',oracle,oracle_id='fixture',
                text_budget={**B,'causal_social_credit':1},all_active=True)
        assert all(u['reward']==-1. for u in r['updates'])
        assert all(x['solo_target']==1. for x in r['native_text']['social_maturation']['activation'].values())
        assert not r['verified'] and r['released'] is None
    finally:c.close()


def test_truncated_positive_raw_utility_cannot_mask_verified_removal():
    c=Cooperation()
    try:
        z=SocialPopulation(c,[Peer('a','correct'),Peer('b','correct',False)],width=1,
                           credit_policy=POLICY,impulse_source_sha256='b'*64)
        r=z.run('s','e',[1.],'Answer?',lambda v:(bool(v),1. if v else 0.),oracle_id='fixture',
                text_budget={**B,'causal_social_credit':1},all_active=True)
        assert not r['verified'] and r['utility']==1.
        assert r['native_text']['social_maturation']['activation']['b']['target']==-1.
        assert r['native_text']['social_maturation']['activation']['a']['target']==1.
        assert r['native_text']['actual_prefix_tokens']==2
    finally:c.close()
