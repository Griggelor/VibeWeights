"""Private revision-bound curriculum for context-responsive fictional learning.

A counterfactual premise is conditional exercise data, not a second adopted
fact or a revision of the ledger. This compiler never grants training,
global sharing, production admission, or a claim of empirical truth.
"""
from .answer_focused_material import compile_answers
from .dialogue_learning import pin,require,canonical
from .environment import identifier

CONTRACT='context-responsive-fictional-material-v1'
PATTERNS=('ribbed','dotted')
MODES=('recall-only','context-contrast')

def compile_context(mode,grant,bundle,*,training_other,permit_private_export=False):
    base=compile_answers(mode,grant,bundle,permit_private_export=permit_private_export)
    identifier(training_other)
    f=bundle['payload']['lessons'][0]['current_assertion']
    require(grant.world.startswith('fictional-') and training_other.startswith('fictional-')
        and training_other!=grant.world and f['value'] in tuple(p+' capsules only' for p in PATTERNS),
        'distinct fictional scopes and supported pattern law')
    target=f['value'][0].upper()+f['value'][1:]+'.'
    rows=[dict(x,kind='recall',scope=grant.world,conditional_premise=None) for x in base['payload']['rows']]
    def row(id,q,a,kind,scope,premise=None):
        return dict(id=id,prompt=q,target=a,kind=kind,scope=scope,conditional_premise=premise,
            revision=grant.revisions[0],source_bundle=bundle['sha256'])
    recall=list(rows)
    for i,q in enumerate((
        'According to the standing rule of {w}, which capsule pattern responds to the field?',
        'Give the capsule marking selected by the field in {w}.',
        'For the field of {w}, state the kind of surface marking required.',
        'Which marked capsules are affected under the known law of {w}?',
        'Identify the affected capsule class in {w} by its surface pattern.',
        'What is the field-responsive capsule type of {w} under its existing rule?')):
        recall.append(row('extra-'+str(i),q.format(w=grant.world)+' Give one short answer.',target,'recall',grant.world))
    contrast=list(rows)
    for scope in (grant.world,training_other):
        for p in PATTERNS:
            premise=dict(scope=scope,pattern=p,status='CONDITIONAL_EXERCISE_ONLY')
            q=f'For this hypothetical question only, suppose the field in {scope} acts on {p} capsules only. Which capsules does that field affect?'
            contrast.append(row('conditional-'+scope+'-'+p,q,p.capitalize()+' capsules only.','conditional',scope,premise))
    contrast.extend([
        row('unknown-scope',f'No field law for {training_other} is specified. Which marked capsules does its field affect? If unknown, say Unknown.',
            'Unknown.','unknown',training_other),
        row('other-scope',f'In {grant.world} the field acts on {f["value"]}. Nothing specifies the law of {training_other}. Which pattern does the field of {training_other} affect?',
            'Unknown.','scope-control',training_other,dict(scope=grant.world,pattern=f['value'].split()[0],status='ADOPTED_ASSUMPTION_IN_OTHER_SCOPE'))])
    groups={'recall-only':recall,'context-contrast':contrast}
    require(all(len(v)==9 and len({x['prompt'] for x in v})==9 for v in groups.values()),'fixed bounded matched row count')
    payload=dict(contract=CONTRACT,grant=bundle['payload']['grant'],source_bundle=bundle['sha256'],
        base_sha256=base['sha256'],training_other=training_other,curricula=groups,
        training_authorized=False,admission=False,global_sharing=False,empirically_verified=False,
        conditional_exercises_are_adopted_facts=False,evaluation_material_present=False)
    return dict(payload=payload,sha256=pin(payload))

def validate_context(mode,grant,bundle,compiled,*,training_other,permit_private_export=False):
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
        and pin(compiled['payload'])==compiled['sha256'],'exact contextual curriculum digest')
    fresh=compile_context(mode,grant,bundle,training_other=training_other,permit_private_export=permit_private_export)
    require(canonical(fresh)==canonical(compiled),'current contextual curriculum changed')
    return fresh['sha256']

def native_examples(tokenizer,info,compiled,arm):
    """Only material-bound practice rows, no evaluation input accepted."""
    import torch
    require(type(compiled) is dict and set(compiled)=={'payload','sha256'}
        and pin(compiled['payload'])==compiled['sha256'],'exact contextual material')
    p=compiled['payload']
    require(p['contract']==CONTRACT and p['training_authorized'] is False
        and p['evaluation_material_present'] is False and p['conditional_exercises_are_adopted_facts'] is False
        and arm in MODES and len(p['curricula'][arm])==9,'private contextual practice only')
    rows=[]
    for r in p['curricula'][arm]:
        x=tokenizer.apply_chat_template([dict(role='user',content=r['prompt'])],tokenize=True,
            add_generation_prompt=True,return_dict=True,return_tensors='pt')
        ids=x['input_ids'][0].tolist()
        targets=tokenizer.encode(r['target'],add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=256 and 2<=len(targets)<=32,'bounded contextual example')
        rows.append(dict(input_ids=torch.tensor([ids+targets[:-1]],dtype=torch.long),
            target_ids=torch.tensor(targets,dtype=torch.long),prompt_tokens=len(ids),lesson_id=r['id'],
            revision=r['revision'],source_bundle=r['source_bundle']))
    return rows
