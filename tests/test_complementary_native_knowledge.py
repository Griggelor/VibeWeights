import copy
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_complementary_native_knowledge as m
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin

def test_actual_disjoint_private_ledger_material(tmp_path):
    pairs=[m.make_evidence(tmp_path,o,'a'*64) for o in m.OWNERS]
    texts=[]
    for owner,(g,b) in zip(m.OWNERS,pairs,strict=True):
        p=tmp_path/(owner+'-knowledge.sqlite')
        s=m.statements(p,g,b)
        assert s==[v['target_sentence'] for v in b['payload']['lessons']]
        assert m.unpack_grant(b)==g
        texts.append(' '.join(s))
        bad=copy.deepcopy(b);bad['payload']['lessons'][0]['target_sentence']='tampered'
        bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError):m.statements(p,g,bad)
    for row in m.cohort():
        assert row['instrument'] in texts[0] and row['instrument'] not in texts[1]
        assert row['key'] in texts[0] and row['key'] in texts[1]
        assert row['place'] not in texts[0] and row['place'] in texts[1]
        assert row['key'] not in row['question'] and row['place'] not in row['question']
        f=m.oracle(row)
        complete=f"The {row['key']} is stored in the {row['place']}."
        assert f((complete,complete))==(True,1.)
        assert f((complete,))==(True,1.)
        assert f((complete,'Unknown.'))==(False,0.)
        assert f((complete+' Or elsewhere.',))==(False,0.)
        assert f(())==(False,0.)
    g,b=pairs[0]
    with Application(m.ROOT,journal_path=tmp_path/(m.OWNERS[0]+'-knowledge.sqlite'),dialogue_owner=g.owner) as a:
        fact=m.facts(g.owner)[0]
        a.semantic_fact('Withdraw this fictional assertion.',world=m.WORLD,action='withdraw',
            query={k:fact[k] for k in ('subject','relation')},expected=g.revisions[0])
    with pytest.raises(ContractError):m.statements(tmp_path/(m.OWNERS[0]+'-knowledge.sqlite'),g,b)
