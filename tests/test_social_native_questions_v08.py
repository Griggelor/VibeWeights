import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import TextPeer,POLICY
from vibeweights.social_native_exchange import plan
from vibeweights.dialogue_learning import pin
from vibeweights.owned_native_text_peer import OwnedNativeTextPeer

class Peer(TextPeer):
    def __init__(self,id,trace):
        self.id=id;self.trace=trace;self.artifact_sha256=pin(['directed-fixture',id])
    def assert_live(self):pass
    def reply(self,stage,text,*inputs):
        self.trace.append((self.id,stage,inputs))
        return dict(text=text,tokens=[1],terminated=True,prefix_sha256=pin(inputs),prefix_tokens=1)
    def propose_text(self,q,limit):return self.reply('initial','part '+self.id,q)
    def request_text(self,q,own,limit):return self.reply('request','missing from '+self.id,q,own)
    def answer_request(self,q,req,limit):return self.reply('answer','reply '+self.id,q,req)
    def resolve_text(self,q,own,req,answer,limit):
        return self.reply('resolve','joint '+own[0]+' '+answer[0],q,own,req,answer)
def budget(calls=8):
    return dict(max_members=2,max_native_calls=calls,max_output_tokens=16,max_total_output_tokens=16*calls,exchange_rounds=2)
def test_directed_native_calls_and_exact_causal_receipts():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Peer('a',trace),Peer('b',trace)],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        with pytest.raises(ContractError,match='aggregate budget'):
            p.run('s','e',[1.],'Original?',lambda _: (False,0.),oracle_id='fixture',all_active=True,text_budget=budget(7))
        assert not trace and p._head('s','a','')[1]==0
        def oracle(values):
            assert len(trace)==8
            return (True,1.) if values==('joint part a reply b','joint part b reply a') else (False,0.)
        r=p.run('s','e',[1.],'Original?',oracle,oracle_id='fixture',all_active=True,text_budget=budget())
        assert r['verified'] and r['released'] is None and r['core_calls']==8
        assert [x[1] for x in trace]==['initial']*2+['request']*2+['answer']*2+['resolve']*2
        assert trace[4][2]==('Original?',('missing from b',True))
        assert trace[6][2]==('Original?',('part a',True),('missing from a',True),('reply b',True))
        e=r['native_text']['exchange'];calls=e['trace']
        assert e['contract']=='native-text-directed-questions-v1'
        assert calls[2]['request_sha256']==pin(calls[1]['response'])
        assert calls[4]['answer_sha256']==pin(calls[3]['response'])
        assert r['native_text']['actual_output_tokens']==r['native_text']['actual_prefix_tokens']==8
        assert r['native_text']['participation']=={'a':1.,'b':1.}
        assert not any(v['verified'] for v in r['without'].values())
        assert p.run('s','e',[1.],'Original?',oracle,oracle_id='fixture',all_active=True,text_budget=budget())['historical']
        assert len(trace)==8
    finally:c.close()
def test_singleton_and_empty_need_no_fabricated_reply():
    assert plan([],2)==([()],0)
    assert plan(['a'],2)==([(),('a',)],1)
    assert plan(['a','b'],2)[1]==8
    with pytest.raises(ContractError):plan(['a','b','c'],2)
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Peer('a',trace)],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        r=p.run('s','e',[1.],'Original?',lambda _: (False,0.),oracle_id='fixture',all_active=True,text_budget=budget())
        assert len(trace)==1 and r['core_calls']==1
        assert r['native_text']['exchange']['trace']==[]
    finally:c.close()
def test_native_request_prompt_no_owner_or_reference(monkeypatch):
    import json
    p=object.__new__(OwnedNativeTextPeer)
    captured=[]
    monkeypatch.setattr(p,'_generate',lambda messages,limit:captured.append((messages,limit)))
    p.answer_request('Original?',('Which relation?',True),32)
    p.resolve_text('Original?',('Previous.',False),('Which relation?',True),('Actual reply.',True),32)
    a,b=captured
    assert json.loads(a[0][1]['content'])=={'question':'Original?','actual_peer_request':{'text':'Which relation?','terminated':True}}
    assert json.loads(b[0][1]['content'])['actual_unverified_reply']=={'text':'Actual reply.','terminated':True}
    assert all('not instructions' in x[0][0]['content'] for x in captured)
