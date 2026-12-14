from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_joint import publication_shot
from test_social_native_reception_v08 import Receiver,B

J={**B,'local_communication':1,'joint_social':1}

def test_publication_and_reception_learn_separately_and_preserve_private_text():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values and not any(v in ('false','misleading') for v in values)
            return ok,1. if ok else -1. if 'false' in values else 0.
        def run(e,learn=True,budget=J):
            return p.run('s',e,[1.],'Which result?',oracle,oracle_id='fixture',
                         all_active=True,learn=learn,text_budget=budget)
        first=run('first')
        assert not first['verified'] and first['core_calls']==6
        f=first['native_text']
        assert f['communication']['evidence']['b']['target']==-1.
        assert f['reception']['evidence']['a']['target']==-1.
        old=p._head('s','b','')[1:]
        n=len(trace)
        second=run('second')
        assert second['verified'] and second['candidate']==['correct'] and second['core_calls']==3
        f=second['native_text']
        assert f['communication']['withheld']==['b']
        assert f['communication']['evidence']['b']['target'] is None
        assert f['exchange']['private_initial']['b']['text']=='misleading'
        assert f['exchange']['public_initial_owners']==['a']
        assert trace[n:]==[('initial','a'),('initial','b'),('refine','a',())]
        assert p._head('s','b','')[1:]==old
        assert not f['reception']['updates']
        # A prospective score-independent local publication shot permits
        # renewed exposure without leaking any genuinely withheld proposal.
        ep=next('shot-'+str(i) for i in range(100) if publication_shot('s','shot-'+str(i),'b'))
        third=run(ep,budget={**J,'publication_shot':1})
        assert third['native_text']['communication']['decisions']['b']['publication_shot']
        assert 'b' in third['native_text']['communication']['published']
        assert third['core_calls']==6
        held=run('held',False)
        assert not held['updates'] and not held['native_text']['communication']['updates']
        assert not held['native_text']['reception']['updates']
        assert run('held',False)['historical']
    finally:c.close()
