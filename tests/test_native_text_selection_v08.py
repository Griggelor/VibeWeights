import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_selection import evaluate_selection,apply_selection
from test_social_native_text_v08 import Peer,pop,oracle,B

def held():
    return [dict(family='family-'+str(i//4),impulse=[1.],payload='New held text '+str(i)+'?',
                 oracle=oracle,oracle_id='fixture',seed=i) for i in range(8)]
def test_existing_selector_text_evidence_only_and_token_cost():
    c=Cooperation()
    try:
        p=pop(c,[Peer('a','correct'),Peer('b','correct')])
        for i in range(8):
            p.run('s','p'+str(i),[1.],'Prior practice text '+str(i)+'?',oracle,
                  oracle_id='fixture',all_active=True,text_budget=B)
        r=evaluate_selection(p,'s','b',held(),dependencies_clear=True,
                             proposal_policy='additive-v1',text_budget=B)
        assert r['proposed']=='ARCHIVED' and r['reason']=='ARCHIVE_NO_MEASURED_LOSS'
        assert r['metrics']['distinct_evaluated_inputs']==8
        assert r['native_text_evidence']['no_logical_token_increase']
        assert not r['native_text_evidence']['residency_change_authorized']
        for f in r['native_text_evidence']['families'].values():
            assert f['included_output_tokens']==8 and f['excluded_output_tokens']==4
        assert all(x['included']['receipt']['released'] is None for x in r['pairs'])
        assert c.db.execute('SELECT COUNT(*) FROM social_episodes_v1').fetchone()==(8,)
        with pytest.raises(ContractError,match='evidence-only'):
            apply_selection(p,'s',r['id'],expected_revision=0)
        bad=held();bad[0]['payload']='Prior practice text 0?'
        with pytest.raises(ContractError,match='overlaps learning'):
            evaluate_selection(p,'s','b',bad,dependencies_clear=True,proposal_policy='additive-v1',text_budget=B)
    finally:c.close()

def test_selector_does_not_archive_inactive_peer_without_actual_held_evaluation():
    c=Cooperation()
    try:
        p=pop(c,[Peer('a','correct'),Peer('b','other')])
        for i in range(8):
            p.run('s','p'+str(i),[1.],'Prior practice '+str(i)+'?',oracle,
                  oracle_id='fixture',all_active=True,text_budget=B)
        # Both fixtures receive different utility: b's solo is not verified.
        assert p._head('s','b','')[0].item()<=0
        r=evaluate_selection(p,'s','b',held(),dependencies_clear=True,
                             proposal_policy='additive-v1',text_budget=B)
        assert r['old']==r['proposed']=='ACTIVE'
        assert all(v['included_owner_evaluations']==0 for v in r['families'].values())
    finally:c.close()
