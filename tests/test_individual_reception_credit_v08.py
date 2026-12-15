import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_reception import combined_target,head,features
from test_social_native_exchange_v08 import Peer
from test_social_native_reception_v08 import B

class Receiver(Peer):
    def propose_text(self,question,limit):
        self.trace.append(('initial',self.id))
        return self.response('unknown' if self.id=='a' else 'correct',question)
    def refine_text(self,question,own,peers,limit):
        self.trace.append(('refine',self.id,peers))
        value='correct' if self.id=='b' or peers else 'unknown'
        return self.response(value,[question,own,peers])

def test_individual_repair_with_verified_redundant_group_and_frozen_replay():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            assert len(trace)%6==0
            ok='correct' in values
            return ok,float(ok)
        def run(session,ep,budget,learn=True):
            return p.run(session,ep,[1.],'New question?',oracle,oracle_id='fixture',
                all_active=True,learn=learn,text_budget=budget)
        old=run('legacy','p',B)
        assert old['verified'] and not old['native_text']['reception']['updates']
        b={**B,'individual_reception_credit':1}
        first=run('new','p',b);r=first['native_text']['reception'];a=r['evidence']['a']
        assert first['verified'] and first['core_calls']==6 and first['oracle_calls']==12
        assert a['group_target'] is None and a['individual_target']==a['target']==1.
        assert a['group_assessment_unchanged'] and a['reason']=='verified_individual_repair'
        assert [u['owner'] for u in r['updates']]==['a']
        width=len(features([1.],first['native_text']['exchange']['initial']['a'],first['native_text']['exchange']['initial']['b']))
        w,rev,h=head(c.db,'new','a',width)
        held=run('new','h',b,False)
        assert not held['native_text']['reception']['updates'] and head(c.db,'new','a',width)[1:]==(rev,h)
        assert run('new','h',b,False)['historical'] and len(trace)==18
        with pytest.raises(ContractError,match='explicit native text budget'):
            run('bad','p',{**b,'local_communication':1,'joint_social':1,'adaptive_depth':1})
        assert len(trace)==18
    finally:c.close()

def test_group_harm_priority_and_no_unqualified_reward():
    yes=dict(verified=True,utility=1.);no=dict(verified=False,utility=0.)
    bad=dict(verified=False,utility=-1.)
    i={'with':yes,'without':no}
    assert combined_target({'with':bad,'without':yes},i)['target']==-1.
    assert combined_target({'with':bad,'without':no},i)['target'] is None
    assert combined_target({'with':no,'without':no},i)['target']==1.
    assert combined_target({'with':yes,'without':yes},{'with':yes,'without':yes})['target'] is None
