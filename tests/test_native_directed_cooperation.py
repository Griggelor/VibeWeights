import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_directed_cooperation as m
from vibeweights.abi import ContractError
from vibeweights.application import Application

def test_fresh_matched_private_sources(tmp_path):
    rows=m.cohort();assert len(rows)==2
    bundles=[m.make_evidence(tmp_path,o,'a'*64) for o in m.OWNERS]
    texts=[]
    for o,b in zip(m.OWNERS,bundles,strict=True):
        g=m.unpack_grant(b)
        texts.append(' '.join(m.statements(tmp_path/(o+'-knowledge.sqlite'),g,b)))
    for row in rows:
        assert row['plant'] in texts[0] and row['plant'] not in texts[1]
        assert row['nutrient'] in texts[0] and row['nutrient'] in texts[1]
        assert row['place'] not in texts[0] and row['place'] in texts[1]
        assert row['nutrient'] not in row['question'] and row['place'] not in row['question']
        answer=f"The {row['nutrient']} is kept in the {row['place']}."
        assert m.oracle(row)((answer,answer))==(True,1.)
        assert m.oracle(row)((answer,'Unknown.'))==(False,0.)
    assert [m.BUDGETS[a]['max_native_calls'] for a in m.ARMS]==[2,4,8]
    g=m.unpack_grant(bundles[0]);f=m.facts(g.owner)[0]
    with Application(m.ROOT,journal_path=tmp_path/(g.owner+'-knowledge.sqlite'),dialogue_owner=g.owner) as app:
        app.semantic_fact('Withdraw.',world=m.WORLD,action='withdraw',query={k:f[k] for k in ('subject','relation')},expected=g.revisions[0])
    with pytest.raises(ContractError):m.statements(tmp_path/(g.owner+'-knowledge.sqlite'),g,bundles[0])
