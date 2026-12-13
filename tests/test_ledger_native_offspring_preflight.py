import json
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_ledger_native_offspring_preflight as m
from vibeweights.application import Application
from vibeweights.semantic_learning_material import validate
def test_actual_ledger_and_disjoint_cohort(tmp_path):
    path=tmp_path/'journal.sqlite'
    materials=list(m.create_material(path,'a'*64))
    rows=m.cohort()
    assert len(rows)==20 and len(materials)==2
    with Application(m.ROOT,journal_path=path,dialogue_owner=m.OWNER) as app:
        for i,(g,b) in enumerate(materials):
            w='ab'[i]
            assert validate(app.dialogue_mode,g,b,permit_private_export=True)==b['sha256']
            for f,lesson in zip(m.FACTS,b['payload']['lessons'],strict=True):
                assert lesson['current_assertion']['value']==f[w]
                assert lesson['target_sentence']==m.text(f,w)
                assert f[w] in lesson['source_utterance']
                assert f['old'] not in lesson['target_sentence']
                assert all(row['question'] not in json.dumps(lesson) for row in rows)
            assert b['payload']['training_authorized'] is False
def test_fixed_gate_not_training_authority():
    rows=m.cohort()
    results=[dict(id=r['id'],text="I don't know." if r['wanted']=='unknown' else r['anchors'][0]+'.',
                  terminated=True,diagnostic_correct=True) for r in rows]
    s=m.summarize(rows,results)
    assert s['lexical_gate'] and not s['training_authorized']
    results[0].update(text='unknown',diagnostic_correct=False)
    assert not m.summarize(rows,results)['lexical_gate']
