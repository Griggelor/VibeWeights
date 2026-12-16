"""Explicitly consented synthetic held control, default denied."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_all_active_replay import audit
from test_social_native_reception_v08 import Receiver
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID

class ConsentingReceiver(Receiver):
    def authorize_diagnostic_publication(self,question):
        return question=='Synthetic control?'

def test_consented_publication_control_keeps_actual_scores_and_frozen_weights():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[ConsentingReceiver('a',trace),ConsentingReceiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def run(e,learn=True,budget=G,q='Synthetic control?',all_active=True):
            return p.run('s',e,[1.],q,classified_feedback,oracle_id=OID,learn=learn,
                all_active=all_active,text_budget=budget)
        first=run('p')
        assert first['native_text']['communication']['evidence']['b']['target']==-1.
        B={**G,'consented_publication_control':1};n=len(trace)
        with pytest.raises(ContractError,match='explicit consent'):run('bad-learning',budget=B)
        with pytest.raises(ContractError,match='explicit consent'):run('bad-consent',False,B,'Other question?')
        with pytest.raises(ContractError,match='explicit consent'):run('bad-members',False,B,all_active=False)
        with pytest.raises(ContractError,match='explicit native text budget'):run('bad-shot',False,{**B,'publication_shot':1})
        assert len(trace)==n
        normal=run('normal',False);control=run('control',False,B)
        a=normal['native_text']['communication'];b=control['native_text']['communication']
        assert a['published']==['a'] and b['published']==['a','b']
        assert a['decisions']['b']['score']==b['decisions']['b']['score']<0
        assert b['decisions']['b']['consented_publication_control'] is True
        assert not b['updates'] and not control['updates'] and not control['native_text']['reception']['updates']
        assert control['released'] is None and control['core_calls']==6 and normal['core_calls']==3
        assert audit(c.db,'s')['episodes']==3
    finally:c.close()

def test_default_owner_refuses_control_before_native_work():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),ConsentingReceiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        with pytest.raises(ContractError,match='explicit consent'):
            p.run('s','control',[1.],'Synthetic control?',classified_feedback,oracle_id=OID,
                learn=False,all_active=True,text_budget={**G,'consented_publication_control':1})
        assert trace==[]
    finally:c.close()
