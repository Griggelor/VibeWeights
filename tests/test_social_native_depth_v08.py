import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_depth import head
from test_social_native_exchange_v08 import Peer

B=dict(max_members=2,max_native_calls=14,max_output_tokens=16,max_total_output_tokens=224,
       exchange_rounds=1,causal_social_credit=1,local_reception=1,local_communication=1,
       joint_social=1,adaptive_depth=2)

class DepthPeer(Peer):
    def propose_text(self,question,limit):
        self.trace.append(('initial',self.id))
        return self.response('seed' if self.id=='a' else 'neutral',question)
    def refine_text(self,question,own,peers,limit):
        self.trace.append(('refine',self.id,own,peers))
        if self.id=='a':out={'seed':'incomplete','incomplete':'correct','correct':'correct'}[own[0]]
        else:out='neutral'
        return self.response(out,[question,own,peers])

def test_local_depth_learns_from_private_stop_shadow_and_freezes_other_heads():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[DepthPeer('a',trace),DepthPeer('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values
            return ok,1. if ok else 0.
        def run(e,learn=True,budget=B):
            return p.run('s',e,[1.],'Which result?',oracle,oracle_id='fixture',
                         all_active=True,learn=learn,text_budget=budget)
        with pytest.raises(ContractError,match='aggregate budget'):
            run('too-small',budget={**B,'max_native_calls':13})
        assert trace==[]
        first=run('first')
        d=first['native_text']['adaptive_depth']
        assert not first['verified'] and first['core_calls']==10
        assert d['actual']['termination']=='all_local_stop'
        assert d['actual']['applied_continuations']==0 and d['actual']['shadow_continuations']==2
        assert d['actual']['final']['a']['text']=='incomplete'
        assert d['actual']['rounds'][0]['alternatives']['a']['text']=='correct'
        assert [x['owner'] for x in d['updates']]==['a']
        assert not first['updates'] and not first['native_text']['communication']['updates']
        assert not first['native_text']['reception']['updates']
        old=head(c.db,'s','a',135)[1:]
        held=run('held',False)
        d=held['native_text']['adaptive_depth']
        assert held['verified'] and d['actual']['applied_continuations']>=1
        assert d['actual']['final']['a']['text']=='correct'
        assert not d['updates'] and head(c.db,'s','a',135)[1:]==old
        n=len(trace)
        assert run('held',False)['historical'] and len(trace)==n
    finally:c.close()
