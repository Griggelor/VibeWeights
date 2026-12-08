import pytest
from vibeweights.abi import ContractError
from vibeweights.knowledge import KnowledgeLedger, Access
from vibeweights.dialogue_learning import DialogueLearning
from vibeweights.conditional_language import render_dialogue, preserves

A=Access('owner')
S='private:owner'

def dialogue(l):
    return DialogueLearning(l,A,scope=S,session='test')

def add(d,slot,a,b,expected=None):
    t=d.turn('turn-'+slot+'-'+str(a),'user','private source text '+str(a)+' '+str(b))
    return d.annotate(slot,a,b,turns=(t.id,),category='assumption',expected=expected)

def learn(d):
    p=add(d,'a',1,2)
    add(d,'b',2,3)
    assert d.derive('proof',1,3)['record'] is not None
    return p

def render(d,q,text,*,language='en',callback=None):
    seen=[]
    def encoder(prompt):
        seen.append(prompt)
        return (1,2)
    def generate(ids,limit):
        assert ids==(1,2)
        assert not d.db.in_transaction
        if callback:callback()
        return (3,)
    r=render_dialogue(d,q,encoder=encoder,generator=generate,decoder=lambda _:text,
        vocab_size=10,language=language,allow_native_output=True)
    assert len(seen)==1 and seen[0]==r['prompt']
    assert 'private source text' not in seen[0]
    return r

def test_conditional_and_unknown_separate_and_cold(tmp_path):
    path=tmp_path/'ledger.sqlite'
    with KnowledgeLedger(path) as l:
        d=dialogue(l); learn(d)
    with KnowledgeLedger(path) as l:
        d=dialogue(l)
        for text,ok in (
            ('Under the documented formal assumptions, 1 comes before 3.',True),
            ('Under the documented formal assumptions, 3 comes before 1.',False),
            ('1 comes before 3.',False),
            ('Under the documented formal assumptions, 1 comes before 3. It is true universally.',False)):
            r=render(d,(1,3),text)
            assert (r['status']=='RELEASED')==ok
            assert r['output']==(text if ok else None)
        r=render(d,(3,1),'The relation cannot be derived from the current stored knowledge.')
        assert r['status']=='RELEASED' and r['semantic_unit']=={'status':'UNKNOWN'}
        assert '"values"' not in r['prompt']
        assert render(d,(3,1),'3 comes after 1.')['status']=='WITHHELD'
        assert render(d,(1,3),'Unter den dokumentierten formalen Annahmen kommt 1 vor 3.',language='de')['status']=='RELEASED'
        assert l.db.execute('PRAGMA quick_check').fetchone()==('ok',)

def test_revision_during_generation_withholds_even_correct_old_sentence(tmp_path):
    path=tmp_path/'ledger.sqlite'
    with KnowledgeLedger(path) as l:
        d=dialogue(l); old=learn(d)
        def correct():
            with KnowledgeLedger(path) as other:
                add(dialogue(other),'a',4,2,expected=old.id)
        r=render(d,(1,3),'Under the documented formal assumptions, 1 comes before 3.',callback=correct)
        assert r['status']=='SOURCE_CHANGED' and r['output'] is None
        assert r['environment']['status']=='OK' and r['current_record'] is None

def test_authorization_and_strict_grammar(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as l:
        d=dialogue(l); learn(d)
        with pytest.raises(ContractError,match='authorization'):
            render_dialogue(d,(1,3),encoder=lambda _:(),generator=lambda *_:(),decoder=lambda _:'',
                vocab_size=10,language='en')
    unit={'status':'UNKNOWN'}
    assert preserves('Aus dem aktuellen gespeicherten Erkenntnisstand nicht ableitbar.',unit,'de')
    assert not preserves('Die Beziehung ist falsch.',unit,'de')
