import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_publication_replay import audit
from vibeweights.qwen3_fragments import _hash
from test_social_native_text_v08 import Peer,B,oracle

@pytest.mark.parametrize('stratified',[False,True])
def test_portable_publication_scores_keep_exact_material(stratified):
    c=Cooperation()
    try:
        p=SocialPopulation(c,[Peer('a','correct'),Peer('b','false')],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        budget={**B,'max_members':2,'causal_social_credit':1,'local_communication':1}
        if stratified:budget['stratified_publication']=1
        p.run('s','p',[1.],'New question?',oracle,oracle_id='fixture',all_active=True,text_budget=budget)
        strict=audit(c.db,'s')
        portable=audit(c.db,'s',portable_scores=True)
        assert portable['final_heads']==strict['final_heads']
        raw=c.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='p'").fetchone()[0]
        record=json.loads(raw);updates=record['native_text']['communication']['updates']
        u=next(x for x in updates if abs(x['after'])>.01)
        u['after']+=2.**-25
        c.db.execute("UPDATE social_episodes_v1 SET receipt=?,receipt_sha=? WHERE session='s' AND episode='p'",
            (json.dumps(record,sort_keys=True,separators=(',',':')),_hash(record)))
        c.db.commit()
        with pytest.raises(ContractError,match='exact replayed publication weight transition'):audit(c.db,'s')
        portable=audit(c.db,'s',portable_scores=True)
        assert not portable['exact_score_replay'] and portable['score_differences']
        assert portable['final_heads']==strict['final_heads'] and portable['decision_signs_preserved']
        assert portable['exact_feature_and_weight_replay']
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE owner='b' AND revision=1")
        c.db.commit()
        with pytest.raises(ContractError,match='exact replayed publication weight transition'):audit(c.db,'s',portable_scores=True)
    finally:c.close()
