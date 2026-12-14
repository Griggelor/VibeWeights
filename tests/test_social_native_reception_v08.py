import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_reception import head,features,target
from test_social_native_exchange_v08 import Peer

class Receiver(Peer):
    def propose_text(self,question,limit):
        self.trace.append(('initial',self.id))
        return self.response('correct' if self.id=='a' else 'misleading',question)
    def refine_text(self,question,own,peers,limit):
        self.trace.append(('refine',self.id,peers))
        if self.id=='a':out='false' if peers else 'correct'
        else:out='neutral'
        return self.response(out,[question,own,peers])

B=dict(max_members=2,max_native_calls=6,max_output_tokens=16,max_total_output_tokens=96,
       exchange_rounds=1,causal_social_credit=1,local_reception=1)

def test_reception_real_counterfactual_and_frozen_history():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            assert len(trace)%6==0
            ok='correct' in values and not any(v in ('false','misleading') for v in values)
            return ok,1. if ok else -1. if 'false' in values else 0.
        def run(e,learn=True,budget=B):
            return p.run('s',e,[1.],'Which result?',oracle,oracle_id='fixture',
                         all_active=True,learn=learn,text_budget=budget)
        with pytest.raises(ContractError,match='aggregate budget'):
            run('preflight',budget={**B,'max_native_calls':5})
        assert trace==[]
        first=run('first')
        assert not first['verified'] and first['core_calls']==6 and first['oracle_calls']==8
        rec=first['native_text']['reception']
        assert rec['evidence']['a']['target']==-1.
        assert rec['evidence']['b']['target'] is None
        assert [u['owner'] for u in rec['updates']]==['a']
        next=run('next',False)
        assert next['verified'] and next['candidate']==['correct','neutral']
        assert not next['native_text']['reception']['decisions']['a']['receive']
        assert not next['updates'] and not next['native_text']['reception']['updates']
        assert run('next',False)['historical'] and len(trace)==12
        c.db.execute("UPDATE social_reception_heads_v1 SET weights='[]' WHERE owner='a'")
        c.db.commit()
        with pytest.raises(ContractError,match='reception head integrity'):run('tampered')
    finally:c.close()

def test_positive_verified_repair_and_unverified_neutral():
    assert target(dict(verified=True,utility=1.),dict(verified=False,utility=0.))==(1.,'verified_reception_repairs')
    assert target(dict(verified=False,utility=1.),dict(verified=False,utility=0.))[0] is None
    assert target(dict(verified=True,utility=1.),dict(verified=True,utility=0.))[0] is None
