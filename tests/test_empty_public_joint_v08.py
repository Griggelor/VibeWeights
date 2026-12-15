"""Actual local fixture updates yield an empty public group; no private verifier calls."""
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_joint import publication_shot
from vibeweights.social_joint_head_replay import audit
from test_social_native_exchange_v08 import Peer
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID

class AlternatingPeer(Peer):
    def harmful(self,q):
        return q=='Both private?' or (q=='First?' and self.id=='b') or (q=='Second?' and self.id=='a')
    def propose_text(self,q,limit):
        self.trace.append(('initial',self.id,q))
        return self.response('misleading' if self.harmful(q) else 'correct',q)
    def refine_text(self,q,own,peers,limit):
        self.trace.append(('refine',self.id,q,peers))
        return self.response('false' if self.harmful(q) else 'correct',[q,own,peers])

def test_empty_public_group_is_not_negative_private_evidence():
    c=Cooperation();trace=[];seen=[]
    try:
        p=SocialPopulation(c,[AlternatingPeer('a',trace),AlternatingPeer('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            seen.append(values);return classified_feedback(values)
        def run(ep,q,learn=True,budget=G):
            return p.run('s',ep,[1.],q,oracle,oracle_id=OID,all_active=True,learn=learn,text_budget=budget)
        first=run('first','First?')
        assert first['native_text']['communication']['evidence']['b']['target']==-1.
        assert first['native_text']['communication']['evidence']['a']['target'] is None
        ep=next('shot-'+str(i) for i in range(100) if publication_shot('s','shot-'+str(i),'b'))
        second=run(ep,'Second?',budget={**G,'publication_shot':1})
        assert second['native_text']['communication']['published']==['a','b']
        assert second['native_text']['communication']['evidence']['a']['target']==-1.
        assert second['native_text']['communication']['evidence']['b']['target'] is None
        n=len(seen);t=len(trace)
        empty=run('empty','Both private?')
        nt=empty['native_text'];res=nt['public_learning_resolution']
        assert nt['communication']['published']==[] and nt['communication']['withheld']==['a','b']
        assert empty['core_calls']==2 and all(x[0]=='initial' for x in trace[t:])
        assert seen[n:]==[()] and empty['candidate']==[] and not empty['verified']
        assert res['response_count']==0 and res['requested_learning'] and not res['effective_learning']
        assert not empty['updates'] and not nt['communication']['updates'] and not nt['reception']['updates']
        n=len(seen);t=len(trace)
        replay=audit(c.db,'s')
        assert replay['episodes']==3 and replay['native_calls']==14
        assert replay['updates']=={'publication':2,'reception':0}
        assert len(seen)==n and len(trace)==t
    finally:c.close()
