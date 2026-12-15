import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from cohort_joint_conflict_control import cohort,WORLDS,oracle
from audit_native_joint_conflict_control import verify_annotations,pair_summary

def annotation(q,texts):
    result=oracle(q)(texts)
    return dict(text_sha256=[pin(t) for t in texts],feedback=result,feedback_sha256=pin(result))

def test_private_only_text_never_enters_original_annotation_review():
    q=cohort(WORLDS[0])['held'][0]
    private=dict(text=q['expected'],tokens=[1],prefix_tokens=3)
    r=dict(core_calls=1,native_text=dict(exchange=dict(initial={},variants={},private_initial={'x':private}),
        semantic_feedback=dict(annotations=[annotation(q,())]),actual_output_tokens=1,actual_prefix_tokens=3))
    assert verify_annotations(q,r,'joint')==dict(public_generations=0,private_initial_calls=1,annotations=1)
    r['native_text']['semantic_feedback']['annotations'].append(annotation(q,(private['text'],)))
    with pytest.raises(ContractError,match='actual public response'):verify_annotations(q,r,'joint')

def test_incomplete_pair_is_not_a_paired_result():
    with pytest.raises(ContractError,match='both completed original worlds'):pair_summary({WORLDS[0]:{}})
