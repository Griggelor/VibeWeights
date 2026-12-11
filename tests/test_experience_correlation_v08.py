from dataclasses import replace
import pytest
from vibeweights.abi import ContractError
from vibeweights.knowledge import Access,KnowledgeLedger
from vibeweights.knowledge_experience import ExperienceEvent

A=Access('alice')

def put(l,key,source,*,parents=(),expected=None,status='VERIFIED',scope='global'):
    return l.store(A,scope=scope,key=key,topic='evidence',values=(1,),
        source=source,parents=parents,expected=expected,status=status)

def event(l,t,p,i,group,*,kind='confirmation',domain='formal'):
    e=ExperienceEvent(i,t.id,'episode','expert','material',kind,domain,
        evidence_revision=p.id,evidence_group=group,verifier='checker')
    assert l.experience.append(A,e)
    return e

def test_aliases_shared_lineage_and_cross_domain_bridge(tmp_path):
    path=tmp_path/'ledger.sqlite'
    with KnowledgeLedger(path) as l:
        t=put(l,'target','target-source')
        root=put(l,'root','original')
        p=put(l,'p','derived-p',parents=(root.id,))
        q=put(l,'q','derived-q',parents=(root.id,))
        third=put(l,'third','another-origin')
        distinct=put(l,'distinct','separate-origin')
        # Same exact revision can appear with multiple declared groups.
        event(l,t,p,'e1','g1')
        event(l,t,p,'e2','g2')
        event(l,t,q,'e3','g3')
        # Bridge from an excluded domain/kind connects the third proof.
        event(l,t,q,'e4','g4',kind='doubt',domain='other')
        event(l,t,third,'e5','g4')
        event(l,t,distinct,'e6','g5')
        baseline=l.experience.projection(A,t.id,domain='formal')
        p1=l.experience.projection(A,t.id,domain='formal',correlate=True)
        assert p1['declared_evidence_group_counts']['confirmation']==5
        c=p1['correlation']
        assert c['historical_component_counts']['confirmation']==2
        assert c['live_evidence_component_counts']['confirmation']==2
        assert c['lineage_revisions_scanned']==5
        assert c['independent_evidence_count'] is None
        assert {k:v for k,v in p1.items() if k!='correlation'}==baseline
        assert 'correlation' not in baseline
        # A stale bridge remains a correlation link; it cannot inflate counts.
        put(l,'root','original',expected=root.id,status='INVALIDATED')
        p2=l.experience.projection(A,t.id,domain='formal',correlate=True)
        assert p2['correlation']['historical_component_counts']['confirmation']==2
        assert p2['correlation']['live_evidence_component_counts']['confirmation']==2
        put(l,'third','another-origin',expected=third.id,status='INVALIDATED')
        p3=l.experience.projection(A,t.id,domain='formal',correlate=True)
        assert p3['correlation']['live_evidence_component_counts']['confirmation']==1
        assert p3['correlation']['historical_component_counts']['confirmation']==2
    with KnowledgeLedger(path) as l:
        assert l.experience.projection(A,t.id,domain='formal',correlate=True)==p3

def test_shared_source_and_logical_revision_identity(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as l:
        t=put(l,'target','target-source')
        p=put(l,'proof','source-a')
        event(l,t,p,'e1','a')
        q=put(l,'proof','source-b',expected=p.id)
        event(l,t,q,'e2','b')
        r=put(l,'another','source-b')
        event(l,t,r,'e3','c')
        c=l.experience.projection(A,t.id,correlate=True)['correlation']
        assert c['historical_component_counts']['confirmation']==1
        assert c['live_evidence_component_counts']['confirmation']==1
        assert c['lineage_revisions_scanned']==3

def test_bounded_scan_and_empty_projection(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as l:
        t=put(l,'target','target-source')
        empty=l.experience.projection(A,t.id,correlate=True)['correlation']
        assert empty['lineage_revisions_scanned']==0
        assert not any(empty['historical_component_counts'].values())
        root=put(l,'root','source-r')
        p=put(l,'proof','source-p',parents=(root.id,))
        event(l,t,p,'e1','a')
        with pytest.raises(ContractError,match='lineage budget'):
            l.experience.projection(A,t.id,domain='unmatched',correlate=True,max_lineage=1)
        with pytest.raises(ContractError,match='correlation policy'):
            l.experience.projection(A,t.id,correlate=1)
        assert l.experience.projection(A,t.id,correlate=True,max_lineage=2)['correlation']['lineage_revisions_scanned']==2
        assert l.db.execute('SELECT COUNT(*) FROM knowledge_experience_v1').fetchone()==(1,)
