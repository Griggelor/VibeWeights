from dataclasses import replace
import pytest
from vibeweights.abi import ContractError
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.dialogue_grounding import PROFILE,ground,restore
from vibeweights.dialogue_learning import extract_relation,pin

def excerpts(text):return [{'actor':'user','text':text}]

def test_grounding_is_reversible_and_does_not_infer_direction():
    normalized,ids=ground(excerpts('Task 59 follows task 23.'))
    assert normalized==excerpts('Task 1 follows task 2.') and ids==(59,23)
    assert restore((2,1),ids)==(23,59)
    assert restore((1,2),ids)==(59,23)
    assert restore(None,ids) is None
    with pytest.raises(ContractError):restore((1,3),ids)
    with pytest.raises(ContractError):restore((1,True),ids)
    normalized,ids=ground(excerpts('Correction: task 61, not 42, follows 19.'))
    assert ids==(61,42,19)
    assert normalized==excerpts('Correction: task 1, not 2, follows 3.')
    assert restore((3,1),ids)==(19,61)

@pytest.mark.parametrize('text',[
    'One precedes two.','Only 12.','1 2 3 4','12 precedes 65.',
    '12 precedes 02.','12.5 precedes 23.','-12 precedes 23.',
    'x12 precedes 23.','ä12 precedes 23.','１２ precedes 23.',
    '1,2 precedes 23.'])
def test_unsupported_numeric_profile_fails_closed(text):
    with pytest.raises(ContractError):ground(excerpts(text))

def test_exact_adapter_provenance_and_legacy_behavior(monkeypatch):
    legacy=BootstrapExpert(BootstrapSpec('teacher','fixture'))
    teacher=BootstrapExpert(replace(legacy.spec,dialogue_profile=PROFILE))
    calls=[];answer=['{"a":2,"b":1}']
    def propose(self,payload):
        calls.append(payload)
        return {'expert':self.spec.id,'model':self.spec.model,'origin':'PRETRAINED',
                'transport':'LOCAL_TEXT','verified':False,'proposal':answer[0]}
    monkeypatch.setattr(BootstrapExpert,'propose',propose)
    import json
    value,prov=extract_relation(teacher,excerpts('Task 59 follows task 23.'),purpose='premise')
    assert value==(23,59)
    assert json.loads(calls[-1])['contract']==PROFILE
    assert json.loads(calls[-1])['excerpts']==excerpts('Task 1 follows task 2.')
    assert prov['request_sha256']==pin(calls[-1]) and prov['response_sha256']==pin(answer[0])
    # Direction remains the teacher's proposal, even when wrong.
    answer[0]='{"a":1,"b":2}'
    assert extract_relation(teacher,excerpts('Task 59 follows task 23.'),purpose='premise')[0]==(59,23)
    answer[0]='{"a":1,"b":3}'
    with pytest.raises(ContractError,match='outside literal alias set'):
        extract_relation(teacher,excerpts('Task 59 follows task 23.'),purpose='query')
    before=len(calls)
    with pytest.raises(ContractError):
        extract_relation(teacher,excerpts('Task 59 follows task 99.'),purpose='query')
    assert len(calls)==before
    answer[0]='{"a":23,"b":59}'
    assert extract_relation(legacy,excerpts('Task 59 follows task 23.'),purpose='query')[0]==(23,59)
    assert json.loads(calls[-1])['contract']=='dialogue-relation-extraction-v2'
    assert json.loads(calls[-1])['excerpts']==excerpts('Task 59 follows task 23.')
    with pytest.raises(ContractError):BootstrapSpec('teacher','fixture',dialogue_profile='unsupported')


def test_direct_guard_uses_exact_legacy_payload_and_retains_direction(monkeypatch):
    from vibeweights.dialogue_grounding import DIRECT_PROFILE
    legacy=BootstrapExpert(BootstrapSpec('teacher','fixture'))
    teacher=BootstrapExpert(replace(legacy.spec,dialogue_profile=DIRECT_PROFILE))
    calls=[];answer=['{"a":23,"b":59}']
    def propose(self,payload):
        calls.append(payload)
        return {'expert':self.spec.id,'model':self.spec.model,'origin':'PRETRAINED',
                'transport':'LOCAL_TEXT','verified':False,'proposal':answer[0]}
    monkeypatch.setattr(BootstrapExpert,'propose',propose)
    text=excerpts('Task 59 follows task 23.')
    v,p=extract_relation(legacy,text,purpose='premise')
    w,q=extract_relation(teacher,text,purpose='premise')
    assert v==w==(23,59) and calls[0]==calls[1]
    assert q=={**p,'literal_guard':{'profile':DIRECT_PROFILE,'ids':[59,23]}}
    answer[0]='{"a":59,"b":23}'
    assert extract_relation(teacher,text,purpose='premise')[0]==(59,23)
    answer[0]='{"a":1,"b":23}'
    with pytest.raises(ContractError,match='outside literal source set'):
        extract_relation(teacher,text,purpose='query')
    answer[0]='null'
    assert extract_relation(teacher,text,purpose='premise')[0] is None
    before=len(calls)
    with pytest.raises(ContractError):
        extract_relation(teacher,excerpts('Task 59 follows task 99.'),purpose='query')
    assert len(calls)==before
    normalized,ids=ground([{'id':7,'actor':'user','text':'Task 59 follows task 23.'}])
    assert normalized==[{'id':7,'actor':'user','text':'Task 1 follows task 2.'}] and ids==(59,23)
