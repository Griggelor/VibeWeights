import pytest
import torch
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_joint import learn_publication
from test_individual_reception_credit_v08 import Receiver,B
from test_social_native_reception_v08 import Receiver as HarmfulReceiver

J={**B,'local_communication':1,'joint_social':1,'individual_reception_credit':1}

def test_redundant_receiver_repair_teaches_sender_in_joint_exchange():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values
            return ok,float(ok)
        r=p.run('s','p',[1.],'New question?',oracle,oracle_id='fixture',all_active=True,text_budget=J)
        nt=r['native_text'];a=nt['reception']['evidence']['a'];b=nt['communication']['evidence']['b']
        assert r['verified'] and r['core_calls']==6
        assert a['individual_target']==a['target']==1. and a['group_target'] is None
        # The matched removal of the source may itself destroy the group;
        # use its actual observed effect, not an inferred duplicate reward.
        assert b['receiver_effect']==1. and b['receiver_effect_individual_only'] and b['target']==1.
        assert nt['communication']['reception_credit_contract']==nt['reception']['credit_contract']
        assert [u['owner'] for u in nt['reception']['updates']]==['a']
        assert any(u['owner']=='b' for u in nt['communication']['updates'])
        h=p.run('s','h',[1.],'New question?',oracle,oracle_id='fixture',all_active=True,text_budget=J,learn=False)
        assert not h['native_text']['communication']['updates'] and not h['native_text']['reception']['updates']
    finally:c.close()

def test_group_harm_priority_and_no_withheld_learning():
    c=Cooperation()
    try:
        d={'a':dict(publish=True),'b':dict(publish=True),'c':dict(publish=False)}
        # B's receiver-only improvement cannot cancel A's observed group harm.
        m={'activation':{'a':dict(marginal=-1.,participation=-1.),'b':dict(marginal=0.,participation=0.)}}
        r={'evidence':{'a':dict(target=None,group_target=None,individual_target=None),
            'b':dict(target=1.,group_target=None,individual_target=1.)}}
        v=learn_publication(c.db,'s','e',{},d,m,r,enabled=False,individual_credit=True)
        assert v['evidence']['a']['target']==-1.
        assert v['evidence']['a']['reason']=='verified_public_group_effect_priority'
        assert v['evidence']['c']['target'] is None and not v['updates']
    finally:c.close()

def test_withheld_initial_never_reaches_receiver_in_individual_mode():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[HarmfulReceiver('a',trace),HarmfulReceiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values and not any(v in ('false','misleading') for v in values)
            return ok,1. if ok else -1. if 'false' in values else 0.
        def run(ep):return p.run('s',ep,[1.],'Which result?',oracle,oracle_id='fixture',all_active=True,text_budget=J)
        run('first');n=len(trace);v=run('second')
        nt=v['native_text']
        assert v['verified'] and v['core_calls']==3 and nt['communication']['withheld']==['b']
        assert nt['communication']['evidence']['b']['target'] is None and not nt['reception']['updates']
        assert trace[n:]==[('initial','a'),('initial','b'),('refine','a',())]
    finally:c.close()
