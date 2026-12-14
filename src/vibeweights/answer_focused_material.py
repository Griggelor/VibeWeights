"""Revision-bound answer-focused learning material for a narrow causal pilot.

No held question accepted, no new fact inferred, no training or sharing grant.
This deliberately supports the single tested relation, not arbitrary parsing.
"""
from .dialogue_learning import pin,require,canonical
from .semantic_learning_material import validate

CONTRACT='answer-focused-causal-material-v1'

def compile_answers(mode,grant,bundle,*,permit_private_export=False):
    validate(mode,grant,bundle,permit_private_export=permit_private_export)
    p=bundle['payload']
    require(p['training_authorized'] is False and p['global_sharing'] is False
            and p['evaluation_material_present'] is False and len(p['lessons'])==1,
            'exact single current private statement')
    lesson=p['lessons'][0];f=lesson['current_assertion']
    require(f['relation']=='acts on' and f['subject'].startswith('The ')
            and f['value'].endswith(' capsules only')
            and grant.world in f['subject'],'supported bounded field-law template')
    subject='the '+f['subject'][4:]
    target=f['value'][0].upper()+f['value'][1:]+'.'
    prompts=(
        'Under the current fictional rule, what does '+subject+' act on? Give the affected capsule type.',
        'Identify the capsule type influenced by '+subject+'.',
        'For '+subject+', name the capsules to which the current rule applies.'
    )
    require(len(set(prompts))==3 and all(f['value'].casefold() not in q.casefold() for q in prompts),
            'three distinct answer-free training requests')
    rows=[dict(id='answer-'+str(i),prompt=q,target=target,revision=lesson['revision'],
               source_bundle=bundle['sha256']) for i,q in enumerate(prompts)]
    payload=dict(contract=CONTRACT,grant=p['grant'],source_bundle=bundle['sha256'],
                 current_statement=lesson['target_sentence'],rows=rows,
                 future_evaluation_material_accepted=False,empirically_verified=False,
                 training_authorized=False,admission=False,global_sharing=False)
    return dict(payload=payload,sha256=pin(payload))

def validate_answers(mode,grant,bundle,compiled,*,permit_private_export=False):
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
            and pin(compiled['payload'])==compiled['sha256'],'exact answer material digest')
    fresh=compile_answers(mode,grant,bundle,permit_private_export=permit_private_export)
    require(canonical(fresh)==canonical(compiled),'current answer material changed')
    return fresh['sha256']

def native_answer_examples(tokenizer,info,compiled):
    import torch
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
            and pin(compiled['payload'])==compiled['sha256'],'exact answer material')
    p=compiled['payload']
    require(p['contract']==CONTRACT and p['training_authorized'] is False
            and p['future_evaluation_material_accepted'] is False and len(p['rows'])==3,
            'private answer-focused material only')
    rows=[]
    for r in p['rows']:
        x=tokenizer.apply_chat_template([dict(role='user',content=r['prompt'])],tokenize=True,
                                         add_generation_prompt=True,return_dict=True,return_tensors='pt')
        ids=x['input_ids'][0].tolist()
        targets=tokenizer.encode(r['target'],add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=256 and 2<len(targets)<=32,'bounded focused answer tokens')
        rows.append(dict(input_ids=torch.tensor([ids+targets[:-1]],dtype=torch.long),
                         target_ids=torch.tensor(targets,dtype=torch.long),prompt_tokens=len(ids),
                         revision=r['revision'],lesson_id=r['id'],source_bundle=r['source_bundle']))
    return rows
