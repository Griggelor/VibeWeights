"""Bounded model verbalization of a cold, independently verified formal result.

This is a scoped, host-authorized language output boundary, not a generic
semantic verifier. It never gives the model the original query or dialogue.
"""
import json
from .abi import ContractError
from .dialogue_learning import DialogueLearning, pair, verbalize_recall
from .environment import Environment, Signal, Limits
from .native_language import NativeLanguageExpert


def semantic_unit(result):
    e=result['environment']
    if e['faults']:
        raise ContractError('inconclusive formal source')
    if result['status']=='VERIFIED_CONDITIONAL':
        if (type(result['record']) is not int or result['record']<1 or e['status']!='OK'
                or e['value']!=result['values']):
            raise ContractError('conditional source binding')
        a,b=pair(*result['values'])
        return {'status':'VERIFIED_CONDITIONAL','relation':'strict-before','values':[a,b]}
    if (result['status']=='UNKNOWN' and result['record'] is None and result['values'] is None
            and e['status']=='STAGNATION' and e['value'] is None):
        return {'status':'UNKNOWN'}
    raise ContractError('inconclusive formal source')


def prompt_for(unit,language):
    if language=='en':
        instruction=('Express only this released result in one English sentence. '
            'For VERIFIED_CONDITIONAL say explicitly under the documented formal assumptions '
            'which number comes before the other. For UNKNOWN say the relation is not derivable '
            'from the current stored knowledge; do not assert an opposite relation. '
            'No additional facts, explanation or headings.')
    elif language=='de':
        instruction=('Drücke ausschließlich dieses freigegebene Ergebnis in einem deutschen Satz aus. '
            'Bei VERIFIED_CONDITIONAL sage ausdrücklich unter den dokumentierten formalen Annahmen, '
            'welche Zahl vor der anderen kommt. Bei UNKNOWN sage, dass die Beziehung aus dem aktuellen '
            'gespeicherten Erkenntnisstand nicht ableitbar ist; behaupte nicht die Gegenrichtung. '
            'Keine zusätzlichen Fakten, Erklärungen oder Überschriften.')
    else:raise ContractError('output language')
    return instruction+'\n'+json.dumps(unit,sort_keys=True,separators=(',',':'))


def preserves(text,unit,language):
    """Finite exact semantic grammar. A rejection is not necessarily a semantic error."""
    if type(text) is not str or len(text)>1024:return False
    s=' '.join(text.strip().casefold().split())
    if unit['status']=='UNKNOWN':
        forms=(
            'the relation is not derivable from the current stored knowledge',
            'the relation cannot be derived from the current stored knowledge',
            'not derivable from the current stored knowledge',
        ) if language=='en' else (
            'die beziehung ist aus dem aktuellen gespeicherten erkenntnisstand nicht ableitbar',
            'aus dem aktuellen gespeicherten erkenntnisstand nicht ableitbar',
            'die beziehung lässt sich aus dem aktuellen gespeicherten erkenntnisstand nicht ableiten',
        ) if language=='de' else ()
    elif unit['status']=='VERIFIED_CONDITIONAL':
        a,b=pair(*unit['values'])
        forms=(
            f'under the documented formal assumptions, {a} comes before {b}',
            f'under the documented formal assumptions, {a} precedes {b}',
            f'under the documented formal assumptions {a} comes before {b}',
        ) if language=='en' else (
            f'unter den dokumentierten formalen annahmen kommt {a} vor {b}',
            f'unter den dokumentierten formalen annahmen liegt {a} vor {b}',
            f'unter den dokumentierten formalen annahmen geht {a} {b} voraus',
        ) if language=='de' else ()
    else:return False
    return any(s in (f,f+'.') for f in forms)


def render_dialogue(dialogue,query,*,encoder,generator,decoder,vocab_size,
                    language,allow_native_output=False,output_limit=64):
    """Read an existing conclusion, propose language, recheck source before release.

    No open write transaction during model callbacks, no arbitrary source
    text or IDs sent. The trusted local host grants access explicitly.
    Rechecking is not a lasting reservation after this function returns.
    """
    if (type(dialogue) is not DialogueLearning or allow_native_output is not True
            or not callable(encoder) or not callable(decoder)
            or language not in ('en','de') or dialogue.db.in_transaction):
        raise ContractError('explicit native output authorization required')
    query=pair(*query)
    before=dialogue.recall(*query)
    unit=semantic_unit(before)
    prompt=prompt_for(unit,language)
    ids=tuple(encoder(prompt))
    req=(dialogue.scope,'language:tokens')
    out=(dialogue.scope,'language:proposal')
    expert=NativeLanguageExpert(dialogue.access.expert,generator,vocab_size=vocab_size,
        scope=dialogue.scope,output_limit=output_limit)
    decoded={}
    def text(tokens):
        if tokens not in decoded:
            value=decoder(tokens)
            if type(value) is not str or len(value)>1024:
                raise ContractError('native output text bounds')
            decoded[tokens]=value
        return decoded[tokens]
    env=Environment([expert],{out:lambda _,v:preserves(text(v),unit,language)}).run(
        [Signal(*req,ids)],out,knowledge=dialogue.ledger,
        access={expert.id:dialogue.access},limits=Limits(steps=2,rounds=3,signals=4))
    # No proof computation; second actual cold recall observes any revisions
    # committed while generation was executing.
    after=dialogue.recall(*query)
    after_unit=semantic_unit(after)
    same=unit==after_unit and before['record']==after['record']
    released=same and env['status']=='OK' and not env['faults']
    return {'status':'RELEASED' if released else ('SOURCE_CHANGED' if not same else 'WITHHELD'),
            'output':text(tuple(env['value'])) if released else None,
            'proposals':[{'tokens':h['values'],'text':decoded.get(h['values'])}
                for h in env['hypotheses'] if h['topic']==out[1]],
            'semantic_unit':unit,'record':before['record'],'current_record':after['record'],
            'reference':verbalize_recall(before),'prompt':prompt,'environment':env,
            'source_unchanged':same}
