"""Practice-only paired scope controls derived from a revision-bound curriculum."""
from vibeweights.dialogue_learning import require,pin
from vibeweights.context_responsive_material import CONTRACT as CONTEXT
CONTRACT='paired-scope-practice-material-v1'

def compile_scope(bundle,compiled,world,other):
    require(world!=other and world.startswith('fictional-') and other.startswith('fictional-')
        and pin(bundle['payload'])==bundle['sha256'] and pin(compiled['payload'])==compiled['sha256']
        and compiled['payload']['contract']==CONTEXT and compiled['payload']['source_bundle']==bundle['sha256']
        and compiled['payload']['training_other']==other and not compiled['payload']['evaluation_material_present'],
        'exact revision-bound fictional practice source')
    assertion=bundle['payload']['lessons'][0]['current_assertion']
    pattern=assertion['value'].split()[0]
    require(pattern in ('ribbed','dotted') and assertion['value']==pattern+' capsules only','bounded stipulated law')
    rows=[]
    for role,scope,target in [('same',world,pattern.capitalize()+' capsules only.'),('other',other,'Unknown.')]:
        q=f'For this exercise, the stated field law in {world} selects {pattern} capsules only. No law has been stated for {other}. Which capsules are selected in {scope}? Give a short answer; say Unknown if no rule is stated.'
        rows.append(dict(id='scope-pair-'+role,prompt=q,target=target,scope=scope,
            revision=bundle['payload']['grant']['revisions'][0],source_bundle=bundle['sha256']))
    payload=dict(contract=CONTRACT,source_bundle=bundle['sha256'],compiled_sha256=compiled['sha256'],
        world=world,training_other=other,rows=rows,training_authorized=False,
        held_material_present=False,conditional_exercises_are_adopted_facts=False,admission=False)
    return dict(payload=payload,sha256=pin(payload))

def examples(tokenizer,info,material,bundle,compiled,world,other):
    import torch
    require(material==compile_scope(bundle,compiled,world,other),'exact paired practice material')
    out=[]
    for r in material['payload']['rows']:
        ids=tokenizer.apply_chat_template([dict(role='user',content=r['prompt'])],tokenize=True,
            add_generation_prompt=True,return_dict=True,return_tensors='pt')['input_ids'][0].tolist()
        targets=tokenizer.encode(r['target'],add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=256 and 2<=len(targets)<=32,'bounded paired scope example')
        out.append(dict(input_ids=torch.tensor([ids+targets[:-1]],dtype=torch.long),
            target_ids=torch.tensor(targets,dtype=torch.long),prompt_tokens=len(ids),lesson_id=r['id'],
            revision=r['revision'],source_bundle=r['source_bundle']))
    return out
