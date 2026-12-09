import pytest
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import parse_relation_proposal


@pytest.mark.parametrize("raw,expected",[
    ('{"a":7,"b":31}',(7,31)),
    ('  ```json\n{"a":7,"b":31}\n```  ',(7,31)),
    ('```json\r\n{"b":12,"a":63}\r\n```',(63,12)),
    ('null',None),
    ('```json\nnull\n```',None),
])
def test_valid_single_value(raw,expected):
    assert parse_relation_proposal(raw)==expected


@pytest.mark.parametrize("raw",[
    '{"a":1,"a":2,"b":3}', '{"a":true,"b":3}', '{"a":1.0,"b":3}',
    '{"a":1,"b":1}', '{"a":0,"b":3}', '{"a":1,"b":65}',
    '{"a":1,"b":3,"why":"x"}', '{"a":NaN,"b":3}', '{"a":"1","b":3}',
    '[1,3]', 'true', 'null null', 'text {"a":1,"b":3}',
    '```json\n{"a":1,"b":3}\n``` trailing',
    '```json\n{"a":1,"b":3}\n```\n```json\nnull\n```',
    '```python\n{"a":1,"b":3}\n```', '{"a":1,"b":',
    " "*8193, None,
])
def test_invalid_transport(raw):
    with pytest.raises(ContractError):
        parse_relation_proposal(raw)
