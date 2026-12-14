import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import TextPeer,POLICY
from vibeweights.dialogue_learning import pin
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_selection import evaluate_selection

class Peer(TextPeer):
    def __init__(self,id,text,terminated=True):
        self.id=id;self.text=text;self.terminated=terminated
        self.artifact_sha256=pin([id,text,terminated]);self.calls=[]
    def assert_live(self):
        if self.artifact_sha256!=pin([self.id,self.text,self.terminated]):
            raise ContractError('changed fixture peer')
    def propose_text(self,question,limit):
        self.calls.append(question)
        return dict(text=self.text,tokens=[1],terminated=self.terminated,
                    prefix_sha256=pin(question),prefix_tokens=1)
B=dict(max_members=4,max_native_calls=4,max_output_tokens=16,max_total_output_tokens=64)
def pop(c,peers):return SocialPopulation(c,peers,width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
def oracle(values):
    assert isinstance(values,tuple) and all(type(v) is str for v in values)
    return ('correct' in values and 'false' not in values, 1. if 'correct' in values and 'false' not in values else -1. if 'false' in values else 0.)
def test_actual_text_receipt_local_credit_and_replay():
    c=Cooperation()
    try:
        p=Peer('a','correct');q=Peer('b','false')
        z=pop(c,[p,q])
        k=dict(oracle_id='fixture',all_active=True,text_budget=B)
        r=z.run('s','e',[1.],'A natural question?',oracle,**k)
        assert r['contributions']['a']['text']=='correct' and r['contributions']['b']['text']=='false'
        assert r['native_text']['solo']['a']['verified'] and not r['verified']
        assert r['native_text']['participation']['b']==-1.
        assert r['released'] is None and r['payload']=='A natural question?'
        assert len(p.calls)==len(q.calls)==1
        assert z.run('s','e',[1.],'A natural question?',oracle,**k)['historical']
        assert len(p.calls)==1
        with pytest.raises(ContractError):z.run('s','e',[1.],'Changed question?',oracle,**k)
        assert z._head('s','a','')[1]==1 and z._head('s','b','')[1]==1
        with pytest.raises(ContractError):evaluate_selection(z,'s','a',[],dependencies_clear=False)
    finally:c.close()
def test_budget_rollback_and_unterminated_not_verified():
    c=Cooperation()
    try:
        p=Peer('a','correct',False);q=Peer('b','other');z=pop(c,[p,q])
        with pytest.raises(ContractError):z.run('s','e',[1.],'Question?',oracle,oracle_id='fixture',all_active=True,
            text_budget={**B,'max_native_calls':1})
        assert not p.calls and not q.calls and z._head('s','a','')[1]==0
        r=z.run('s','e',[1.],'Question?',oracle,oracle_id='fixture',all_active=True,text_budget=B)
        assert not r['verified'] and not r['native_text']['solo']['a']['verified']
        assert z._head('s','a','')[0].item()<=0
    finally:c.close()
def test_growth_neutral_heads_and_numeric_rejected():
    c=Cooperation()
    try:
        a=Peer('a','correct');b=Peer('b','other');z=pop(c,[a])
        z.run('s','e',[1.],'Question?',oracle,oracle_id='fixture',all_active=True,text_budget=B)
        with pytest.raises(ContractError):z.extend('s',[b],expected_sha=_hash(z.spec))
        g=z.extend('s',[b],expected_sha=_hash(z.spec),allow_reference=True)
        assert g._head('s','b','')[1]==0 and g._head('s','a','')[1]==1
        with pytest.raises(ContractError):z.run('s','e2',[1.],'Next?',oracle,oracle_id='fixture',all_active=True,text_budget=B)
        r=g.run('s','e2',[1.],'Next?',oracle,oracle_id='fixture',all_active=True,text_budget=B,learn=False)
        assert r['population_sha256']==_hash(g.spec) and not r['updates']
        with pytest.raises(ContractError):g.run('s','numeric',[1.],[1.],oracle,oracle_id='fixture',all_active=True,text_budget=B)
    finally:c.close()
