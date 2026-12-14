import json
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_causal_offspring_pilot as m

def test_fixed_held_arms_and_no_retrieval():
    rows=m.cohort()
    assert len(rows)==8 and m.STEPS==4
    rule='Example secret field rule.'
    for r in rows:
        prompt=m.messages(r,'parent',rule)
        for arm in ('clone','rule-only','experience'):
            assert m.messages(r,arm,rule)==prompt
        assert rule not in str(prompt) and r['criterion'] not in str(prompt)
        explicit=m.messages(r,'explicit-reference',rule)
        if r['kind'] in ('rule','transfer','unknown'):
            assert rule in str(explicit) and explicit[-1]==prompt[-1]
        else:
            assert explicit==prompt

def test_original_archive_pin_required(tmp_path):
    p=tmp_path/'wrong.zip';p.write_bytes(b'wrong')
    with pytest.raises(RuntimeError,match='exact dev502'):
        m.load_original(p)

def test_new_questions_not_historical_transfer():
    from probe_actual_world_experience_transfer import TESTS
    from probe_native_world_model_competition import TESTS as ORIGINAL
    assert not {r['question'] for r in m.cohort()} & {r['question'] for r in (*TESTS,*ORIGINAL)}
