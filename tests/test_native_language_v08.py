import pytest
from vibeweights.abi import ContractError
from vibeweights.environment import Environment, Signal, Limits
from vibeweights.native_language import NativeLanguageExpert

REQ=('global','language:tokens')
OUT=('global','language:proposal')


def test_native_language_is_proposal_only_until_independent_release():
    calls=[]
    def generate(tokens, budget):
        calls.append((tokens,budget))
        return (9,8)
    expert=NativeLanguageExpert('language@1',generate,vocab_size=10,output_limit=3)
    r=Environment([expert],{}).run([Signal(*REQ,(1,2))],OUT)
    assert r['status']=='STAGNATION' and r['value'] is None and not r['faults']
    assert calls==[((1,2),3)]
    assert r['hypotheses']==[{'scope':'global','topic':OUT[1],'source':expert.id,'values':(9,8)}]
    assert all(f['topic']!=OUT[1] for f in r['facts'])
    r=Environment([expert],{OUT:lambda _,v:v==(9,8)}).run([Signal(*REQ,(1,2))],OUT)
    assert r['status']=='OK' and r['value']==[9,8] and len(calls)==2
    r=Environment([expert],{OUT:lambda _,v:False}).run([Signal(*REQ,(1,2))],OUT)
    assert r['status']=='STAGNATION' and r['value'] is None and len(calls)==3


@pytest.mark.parametrize('bad', [(1.0,),(-1,),(10,),(1,2,3)])
def test_bad_input_never_calls_generator(bad):
    calls=[]
    expert=NativeLanguageExpert('language',lambda *a:calls.append(a),
                                 vocab_size=10,input_limit=2)
    r=Environment([expert],{OUT:lambda *_:True}).run([Signal(*REQ,bad)],OUT)
    assert r['status']!='OK' and r['value'] is None and r['faults'] and not calls


@pytest.mark.parametrize('bad', [(),(1.0,),(-1,),(10,),(1,2,3)])
def test_bad_output_never_becomes_hypothesis(bad):
    expert=NativeLanguageExpert('language',lambda *_:iter(bad),vocab_size=10,output_limit=2)
    r=Environment([expert],{OUT:lambda *_:True}).run([Signal(*REQ,(1,))],OUT)
    assert r['status']!='OK' and r['value'] is None and r['faults'] and not r['hypotheses']


def test_generator_consumption_is_bounded_and_unrelated_signal_inactive():
    consumed=[]
    def generate(*_):
        for i in range(100):
            consumed.append(i)
            yield 1
    expert=NativeLanguageExpert('language',generate,vocab_size=10,output_limit=2)
    r=Environment([expert],{}).run([Signal('global','unrelated',(1,))],OUT)
    assert r['steps']==0 and not consumed
    r=Environment([expert],{}).run([Signal(*REQ,(1,))],OUT)
    assert r['faults'] and consumed==[0,1,2]


def test_scope_and_constructor_validation():
    from vibeweights.knowledge import Access,KnowledgeLedger
    expert=NativeLanguageExpert('language',lambda *_:(2,),vocab_size=10,scope='private:language')
    with KnowledgeLedger(':memory:') as ledger:
        goal=('private:language',OUT[1])
        r=Environment([expert],{goal:lambda _,v:v==(2,)}).run(
            [Signal('private:language',REQ[1],(1,))],goal,knowledge=ledger)
        assert r['status']=='OK' and r['value']==[2]
    for kw in ({'vocab_size':True},{'vocab_size':10,'input_limit':4097},
               {'vocab_size':10,'output_limit':0},{'vocab_size':10,'request':OUT[1]}):
        with pytest.raises(ContractError):
            NativeLanguageExpert('language',lambda *_:(1,),**kw)
