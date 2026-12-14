"""Compile private current world experience into scoped linguistic lessons.

No automatic truth or training authority. Historical observations and
reviewed expectations are not held test data; rejected predictions never
become unconditional training targets. Revalidate exact ledger first.
"""
from .dialogue_learning import pin,require,canonical
from .world_learning_material import validate

CONTRACT='world-causal-curriculum-v1'

def compile_curriculum(mode,grant,bundle,*,permit_private_export=False):
    validate(mode,grant,bundle,permit_private_export=permit_private_export)
    p=bundle['payload'];cur=p['current_hypothesis'];history=p['history'];rounds=p['comparisons']
    require(p['training_authorized'] is False and p['empirically_verified'] is False
            and p['global_sharing'] is False and p['future_evaluation_material_accepted'] is False,
            'bounded epistemic experience only')
    scope='In the fictional world '+grant.world+', under the tested conditions, '
    rule=cur['rule']
    current='The currently supported working hypothesis is: '+rule
    # Deliberately separate two curricula: declaration rehearsal vs actual
    # evidence and application. The same number of examples, not a claim
    # of identical token counts or compute.
    def example(id,prompt,target,records,kind):
        require(type(prompt) is str and 0<len(prompt)<=5000
                and type(target) is str and 0<len(target)<=3000
                and len(set(records))==len(records),'bounded exact lesson')
        return dict(id=id,prompt=prompt,target=target,source_records=records,kind=kind,
                    world=grant.world,revision=grant.revision,empirically_verified=False)
    direct_prompts=[
        'What is the current working law?',
        'State the current supported causal rule.',
        'Which working hypothesis survived the comparative experiments?',
        'What rule should be used for predictions under the tested conditions?']
    # Up to eight historical rounds. Match number of examples by cycling
    # wording, not by using any held question or its answer.
    n=2+len(rounds)
    require(4<=n<=10,'bounded comparative lesson count')
    rule_only=[example('rule-'+str(i),scope+direct_prompts[i%len(direct_prompts)],current,
                       [cur['record']],'current-rule') for i in range(n)]
    evidence=[example('current-rule',scope+direct_prompts[0],current,[cur['record']],'current-rule')]
    old=history['initial'];obs=history['observation'];ass=history['assessment'];pred=history['prediction']
    require(ass['verdict']=='conflict','original contrary evidence')
    # Preserve the old law as a historical hypothesis only. Target states
    # both the observed conflict and the bounded current hypothesis.
    contrast_prompt=(scope+'the earlier hypothesis was: '+old['rule']+' The registered prediction was: '
                     +pred['expectation']+' The later observation was: '+obs['text']
                     +' Explain the status of the old hypothesis and state the current one.')
    evidence.append(example('revision',contrast_prompt,
        'The earlier hypothesis is conflicted. '+ass['rationale']+' '+current,
        [old['record'],pred['record'],obs['record'],ass['record'],cur['record']],'revision'))
    for i,round in enumerate(rounds):
        selected=[x for x in round['predictions'] if x['candidate']['record']==cur['candidate']]
        require(len(selected)==1 and selected[0]['verdict']=='support','only supported current predictions')
        x=selected[0]
        require(x['candidate']['rule']==rule and x['candidate']['conditions']==cur['conditions'],'exact current hypothesis')
        # The reviewed positive expectation and actual outcome are both
        # retained, with an explicit scope. Neither losing output nor a
        # future criterion is ever a positive training target.
        target=('Under the current working hypothesis: '+x['prediction']['expectation']
                +' The recorded observation was: '+round['observation']['text'])
        evidence.append(example('application-'+str(i),scope+cur['conditions']+' '+round['scenario'],
            target,[cur['record'],x['prediction']['record'],round['observation']['record'],round['assessment']['record']],
            'historical-application'))
    require(len(evidence)==len(rule_only)==n,'matched example count')
    payload=dict(contract=CONTRACT,grant=p['grant'],source_bundle=bundle['sha256'],
                 curricula={'rule-only':rule_only,'experience':evidence},
                 rejected_predictions_as_targets=False,future_evaluation_material_accepted=False,
                 actual_parent_material_verified=False,training_authorized=False,admission=False,
                 equal_example_count=True,equal_compute_claim=False)
    return dict(payload=payload,sha256=pin(payload))

def validate_curriculum(mode,grant,bundle,compiled,*,permit_private_export=False):
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
            and pin(compiled['payload'])==compiled['sha256'],'exact curriculum digest')
    fresh=compile_curriculum(mode,grant,bundle,permit_private_export=permit_private_export)
    require(canonical(compiled)==canonical(fresh),'stale or modified curriculum')
    return fresh['sha256']

def native_examples(tokenizer,info,compiled,arm):
    """Actual native teacher-forcing tensors, not execution permission.
    Caller must revalidate current material and independently qualify model.
    """
    import torch
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
            and pin(compiled['payload'])==compiled['sha256'],'exact curriculum digest')
    p=compiled['payload']
    require(p['contract']==CONTRACT and p['training_authorized'] is False
            and p['future_evaluation_material_accepted'] is False
            and arm in ('rule-only','experience'),'private experimental curriculum only')
    examples=[]
    for row in p['curricula'][arm]:
        x=tokenizer.apply_chat_template([dict(role='user',content=row['prompt'])],tokenize=True,
                                         add_generation_prompt=True,return_dict=True,return_tensors='pt')
        ids=x['input_ids'][0].tolist()
        tail=tokenizer.encode(row['target'],add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=512 and 2<len(tail)<=256,'native curriculum token budget')
        examples.append(dict(revision=row['revision'],input_ids=torch.tensor([ids+tail[:-1]],dtype=torch.long),
                             target_ids=torch.tensor(tail,dtype=torch.long),prompt_tokens=len(ids),
                             source_bundle=p['source_bundle'],lesson_id=row['id']))
    return examples
