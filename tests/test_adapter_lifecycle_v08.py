import json
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.factory import Catalog
from vibeweights.adapter_constructor import AdapterConstructor
from vibeweights.adapter_lifecycle import AdapterConstructionLifecycle

def chooser(action):
    e=AdapterConstructor()
    with torch.no_grad():
        for p in e.parameters():p.zero_()
        e.network[-1].bias.fill_(2.)
        e.network[-1].bias[action]=-2.
    return e

def rows(seed,zero=False):
    g=torch.Generator().manual_seed(seed)
    result=[]
    for _ in range(3):
        x=torch.randn(1,4,32,generator=g);t=torch.ones_like(x)
        result.append((x,t,torch.zeros_like(x) if zero else x*.1))
    return result

def plan(l,cycle,e,train):
    return l.plan(cycle,e,train,source_pin='a'*64,target_pin='b'*64,
        source_port='layer:2',target_port='layer:4',steps=128,seed=301)

def test_skip_persistent_cold_and_no_admission(tmp_path):
    c=Catalog(tmp_path);l=AdapterConstructionLifecycle(c);e=chooser(0);train=rows(1,True)
    p=plan(l,'no-gap',e,train);assert plan(l,'no-gap',e,train)==p
    b=l.build('no-gap',train,expected_plan=p['sha256'])
    assert b['record']['payload']['material'] is None
    with pytest.raises(ContractError,match='overlap'):l.qualify('no-gap',train,expected_build=b['sha256'],evaluator_id='test')
    q=l.qualify('no-gap',rows(2,True),expected_build=b['sha256'],evaluator_id='test')
    assert q['record']['kind']=='QUALIFIED_STRUCTURAL' and not q['record']['payload']['active']
    c.close();c=Catalog(tmp_path);l=AdapterConstructionLifecycle(c)
    assert l.history('no-gap')==[p,b,q]
    assert l.qualify('no-gap',rows(2,True),expected_build=b['sha256'],evaluator_id='test')==q
    assert c.list()==[];c.close()

def test_real_build_integrity_and_rejected_skip(tmp_path):
    c=Catalog(tmp_path);l=AdapterConstructionLifecycle(c);e=chooser(2);train=rows(10)
    p=plan(l,'new-gap',e,train)
    with pytest.raises(ContractError,match='data changed'):l.build('new-gap',rows(11),expected_plan=p['sha256'])
    b=l.build('new-gap',train,expected_plan=p['sha256'])
    assert b['record']['payload']['optimizer_steps']==128 and l.load('new-gap',expected_build=b['sha256']) is not None
    q=l.qualify('new-gap',rows(12),expected_build=b['sha256'],evaluator_id='held')
    assert q['record']['kind'] in ('QUALIFIED_STRUCTURAL','REJECTED') and not q['record']['payload']['active']
    mat=b['record']['payload']['material'];path=c.root/(mat['file_sha256']+'.safetensors')
    path.write_bytes(b'corrupted')
    with pytest.raises(ContractError,match='integrity'):l.load('new-gap',expected_build=b['sha256'])
    p=plan(l,'wrong-skip',chooser(0),train);b=l.build('wrong-skip',train,expected_plan=p['sha256'])
    q=l.qualify('wrong-skip',rows(12),expected_build=b['sha256'],evaluator_id='held')
    assert q['record']['kind']=='REJECTED'
    c.close()

def test_tamper_and_policy_drift(tmp_path):
    c=Catalog(tmp_path);l=AdapterConstructionLifecycle(c);e=chooser(0);train=rows(3)
    p=plan(l,'cycle',e,train)
    with pytest.raises(ContractError,match='plan changed'):plan(l,'cycle',chooser(1),train)
    raw=c.db.execute('SELECT record FROM adapter_construction_events_v1').fetchone()[0]
    value=json.loads(raw);value['payload']['decision']['action']='raw8'
    with c.db:c.db.execute('UPDATE adapter_construction_events_v1 SET record=?',(json.dumps(value),))
    with pytest.raises(ContractError,match='integrity'):l.history('cycle')
    c.close()


def test_realistic_template_split_budget():
    from vibeweights.adapter_lifecycle import _data,MAX_SPLIT_TOKENS
    g=torch.Generator().manual_seed(302)
    xs=[torch.randn(1,128,32,generator=g) for _ in range(9)]
    valid=[(x,x.clone(),x*.01) for x in xs[:8]]
    _,meta=_data(valid)
    assert meta['tokens']==MAX_SPLIT_TOKENS==1024
    with pytest.raises(ContractError,match='token budget'):
        _data(valid+[(xs[8],xs[8].clone(),xs[8]*.01)])
