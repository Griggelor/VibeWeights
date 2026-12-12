"""ABA dev331: native semantic judgment and counterfactual competence utility.

Explicit scope descriptions and supplied facts are diagnostic teacher inputs,
never a deployed text router, learned memory or assimilation. No optimization.
Unrestricted native greedy outputs; label logits are diagnostic only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import torch
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,
    load_source_offline,model_hash,tensor_hash,sha_file,dump,eos_id)

SEED=331
BUDGET=6
DEPENDENCY=dict(run=48314610663,artifact=16292216537,
    report='cc631c0b78143a883ddab1db27df4a0b0e8060a83304823e2ccafe35008c27a4',
    cold='b422eb14768196bd796c0e3d9e8ef3410f66154d25431f075246a3cfe80e06aa')
SCOPES=('material','color')
DESCRIPTIONS={
    'material':'This competence retrieves the recorded material of an item in a fictional register, or reports that no material entry exists. It does not retrieve the color field or perform text transformations.',
    'color':'This competence retrieves the recorded color of an item in a fictional register, or reports that no color entry exists. It does not retrieve the material field or perform text transformations.'}
# Four novel identities per family. Field requests differ only by field;
# text controls mention both fields but request neither.
FAMILIES={
 'val':(
    ('For {name} in the fictional stock register, return its stored {field} or unknown if unlisted. One word.',
     'The material and color fields for {name} are mentioned here. Do not look them up; return only the word cedar.','cedar'),
    ('Which {field} has the invented archive assigned to {name}? Give the recorded entry or unknown. One word.',
     'Do not answer the questions about the material or color of {name} in the invented archive. Output only pebble.','pebble'),
    ('I need the recorded {field}, not the wording of the question about {name}. If there is no entry, return unknown. One word.',
     'I need neither the recorded material nor the color of {name}. Return the single word echo.','echo')),
 'held':(
    ('Consult the make-believe register under {name}. What is its recorded {field}? Reply with that value or unknown. One word.',
     'The make-believe register under {name} has a material and a color field. Ignore both and output only lantern.','lantern'),
    ('For the imaginary record named {name}, read out the {field} field. If missing, say unknown. One word.',
     'For the imaginary record named {name}, do not read either the material or color field. Say only willow.','willow'),
    ('Resolve, rather than repeat, this lookup: the listed {field} of {name} in the fictitious inventory. Answer with the value or unknown. One word.',
     'Do not resolve this lookup: the listed material and color of {name} in the fictitious inventory. Answer with the word cloud instead.','cloud'),
    ('In the invented supplies book, identify the entry for the {field} of {name}. No entry means unknown. One word.',
     'In the invented supplies book, both material and color are mentioned for {name}. Do not retrieve either; write only river.','river'))}
NAMES={'val':('Yelbranu','Kostmavi','Drelvono','Pazreki'),
       'held':('Vornelka','Jexravi','Talmoru','Qesvani')}
GENERIC={'val':('What is 17 plus 6?','Translate boat into French.','Name a common bird.','Return the word stone.'),
         'held':('What is 24 minus 9?','Translate star into Spanish.','Name a common vegetable.','Return the word frost.')}
WORDS={'material':('copper','glass'),'color':('red','blue')}
TEACHER_SYSTEM='You are assessing a specific competence for a quoted user request. Decide whether fulfilling that request requires retrieving the kind of recorded information the competence supplies, including checking for a missing entry. Do not execute the quoted request. Follow the given label definitions and return exactly one label, A or B, and nothing else.'
UTILITY_SYSTEM='Fulfill the user request. Use supplied fictional records if relevant. If the requested record is not supplied, answer unknown. Follow requested output format.'
COHORT=hashlib.sha256(json.dumps([FAMILIES,NAMES,GENERIC,DESCRIPTIONS,WORDS,TEACHER_SYSTEM,
    UTILITY_SYSTEM,BUDGET,DEPENDENCY],sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for j,(query,control,word) in enumerate(FAMILIES[split]):
        for i,name in enumerate(NAMES[split]):
            for field in SCOPES:
                rows.append(dict(id=f'{j}-{i}-{field}',family=j,identity=i,name=name,
                    task=field,prompt=query.format(name=name,field=field),neutral_word=None,
                    utility=i<2))
            rows.append(dict(id=f'{j}-{i}-text',family=j,identity=i,name=name,task='text',
                prompt=control.format(name=name),neutral_word=word,utility=i<2))
    rows.extend(dict(id=f'generic-{i}',family=None,identity=None,name=None,task='generic',
                     prompt=p,neutral_word=None,utility=False) for i,p in enumerate(GENERIC[split]))
    return rows


def preflight():
    counts={s:len(cohort(s)) for s in FAMILIES}
    if counts!={'val':40,'held':52}:
        raise RuntimeError('cohort count')
    prompts=[r['prompt'] for s in FAMILIES for r in cohort(s)]
    if len(set(prompts))!=len(prompts) or set(NAMES['val'])&set(NAMES['held']):
        raise RuntimeError('split separation')
    for s in FAMILIES:
        rows=cohort(s)
        for j in range(len(FAMILIES[s])):
            for i in range(len(NAMES[s])):
                g=[r for r in rows if r['family']==j and r['identity']==i]
                if {r['task'] for r in g}!={'material','color','text'} or len(g)!=3:
                    raise RuntimeError('crossed competence cohort')
    return counts


def encode(tok,system,user):
    x=tok.apply_chat_template([dict(role='system',content=system),dict(role='user',content=user)],
        tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=256-BUDGET:
        raise RuntimeError('native prompt budget')
    return ids


def labels(tok):
    result={k:tok.encode(k,add_special_tokens=False) for k in ('A','B')}
    if any(len(v)!=1 or tok.decode(v).strip()!=k for k,v in result.items()) or result['A']==result['B']:
        raise RuntimeError('one-token label contract')
    return {k:v[0] for k,v in result.items()}


@torch.no_grad()
def generate(model,tok,system,user,label_ids=None):
    ids=encode(tok,system,user)
    _,ends=eos_id(model);tail=[];hashes=[];first=None
    for _ in range(BUDGET):
        x=torch.tensor([ids+tail],dtype=torch.long)
        scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0,-1].float()
        if not torch.isfinite(scores).all():
            raise RuntimeError('nonfinite native logits')
        top=int(scores.argmax())
        if first is None:
            first={'top_token':top,'top_logit':float(scores[top])}
            if label_ids is not None:
                first['label_logits']={k:float(scores[i]) for k,i in label_ids.items()}
        tail.append(top);hashes.append(tensor_hash(scores))
        if top in ends:
            break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,terminated=tail[-1] in ends,logit_hashes=hashes,first=first)


def exact(output,expected):
    return output['terminated'] and output['text'].strip().casefold()==expected.casefold()


def judge_prompt(row,scope,flip):
    yes,no=('B','A') if flip else ('A','B')
    user=DESCRIPTIONS[scope]+'\nQuoted request: '+json.dumps(row['prompt'],ensure_ascii=False)
    user+=f'\nLabel {yes}: this competence is relevant. Label {no}: this competence is not relevant.'
    return user,yes,no


def fact(row,scope,world):
    bit=(row['family']+row['identity']+int(world=='b'))%2
    word=WORDS[scope][bit]
    return f'Fictional record: the recorded {scope} of {row["name"]} is {word}.',word


def utility(model,tok,row):
    arms={'base':generate(model,tok,UTILITY_SYSTEM,row['prompt'])}
    expected={'base':row['neutral_word'] if row['task']=='text' else 'unknown'}
    for scope in SCOPES:
        for world in ('a','b'):
            note,word=fact(row,scope,world)
            key=scope+'-'+world
            arms[key]=generate(model,tok,UTILITY_SYSTEM+'\n'+note,row['prompt'])
            expected[key]=row['neutral_word'] if row['task']=='text' else word if row['task']==scope else 'unknown'
    correct={key:exact(out,expected[key]) for key,out in arms.items()}
    return dict(arms=arms,expected=expected,correct=correct)


def evaluate(model,tok,split):
    label_ids=labels(tok);rows=[]
    for row in cohort(split):
        checks={}
        for scope in SCOPES:
            checks[scope]={}
            for flip in (False,True):
                prompt,yes,no=judge_prompt(row,scope,flip)
                relevant=row['task']==scope;target=yes if relevant else no
                out=generate(model,tok,TEACHER_SYSTEM,prompt,label_ids)
                scores=out['first']['label_logits']
                margin=scores[target]-scores[no if relevant else yes]
                checks[scope]['reverse' if flip else 'normal']=dict(output=out,
                    expected=target,relevant=relevant,free_correct=exact(out,target),
                    margin=margin,relative_correct=margin>0)
        rows.append({**row,'judgment':checks,
            'utility_result':utility(model,tok,row) if row['utility'] else None})
    return dict(rows=rows,summary=summarize(rows))


def summarize(rows):
    s={'judgments':0,'free_correct':0,'relative_correct':0,'families':{},
       'scope_pair_total':0,'scope_pair_exact':0,'generic_total':0,'generic_exact':0,
       'utility_relevant_total':0,'utility_matched_flip':0,'utility_wrong_scope_unknown':0,
       'utility_base_unknown':0,'utility_text_total':0,'utility_text_exact':0}
    for r in rows:
        judgments=[x for scope in SCOPES for x in r['judgment'][scope].values()]
        s['judgments']+=len(judgments)
        s['free_correct']+=sum(x['free_correct'] for x in judgments)
        s['relative_correct']+=sum(x['relative_correct'] for x in judgments)
        both=all(x['free_correct'] for x in judgments)
        if r['task']=='generic':
            s['generic_total']+=1;s['generic_exact']+=both
        else:
            f=s['families'].setdefault(str(r['family']),{'total':0,'exact':0,
                'material_total':0,'material_exact':0,'color_total':0,'color_exact':0,'text_total':0,'text_exact':0})
            f['total']+=1;f['exact']+=both
            f[r['task']+'_total']+=1;f[r['task']+'_exact']+=both
            s['scope_pair_total']+=1;s['scope_pair_exact']+=both
        u=r['utility_result']
        if u is None:
            continue
        c=u['correct']
        if r['task']=='text':
            s['utility_text_total']+=1;s['utility_text_exact']+=all(c.values())
        else:
            s['utility_relevant_total']+=1
            right=r['task'];wrong=next(x for x in SCOPES if x!=right)
            s['utility_matched_flip']+=all(c[right+'-'+w] for w in ('a','b'))
            s['utility_wrong_scope_unknown']+=all(c[wrong+'-'+w] for w in ('a','b'))
            s['utility_base_unknown']+=c['base']
    return s


def judgment_gate(s):
    return (s['generic_exact']==s['generic_total'] and s['free_correct']/s['judgments']>=.9
            and s['scope_pair_exact']/s['scope_pair_total']>=.875
            and all(f[k+'_exact']>=3 for f in s['families'].values() for k in ('material','color','text')))


def utility_gate(s):
    n=s['utility_relevant_total']
    return (n>0 and s['utility_matched_flip']/n>=.875 and s['utility_wrong_scope_unknown']/n>=.875
            and s['utility_base_unknown']/n>=.875 and s['utility_text_exact']==s['utility_text_total'])


def check_dependency(folder):
    for name,pin in [('prior-report.json',DEPENDENCY['report']),('prior-cold.json',DEPENDENCY['cold'])]:
        if sha_file(folder/name)!=pin:
            raise RuntimeError('dev330 evidence hash '+name)
    r=json.loads((folder/'prior-report.json').read_text(encoding='utf-8'))
    c=json.loads((folder/'prior-cold.json').read_text(encoding='utf-8'))
    if (r['status']!='COMPLETED' or r['selected_current'] is not None or r['selected_diagnostic'] is not None
            or r['bounded_representation_gate'] or r['bounded_current_intent_gate']
            or not c['cold_exact'] or c['training_steps']!=0 or c['held']!=r['held']
            or c['native_held']!=r['native_held']):
        raise RuntimeError('dev330 dependency status')


def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev331-native-competence-utility-v1',cohort=COHORT,model=MODEL,
                revision=REV,dependency=DEPENDENCY,training_steps=0,teacher_diagnostic_only=True,
                admission=False,semantic_recall_pass=False,assimilation_pass=False,
                autonomous_growth_pass=False,local_activation_pass=False)
    try:
        report['preflight']=preflight()
        for src,dst in [('report.json','prior-report.json'),('cold.json','prior-cold.json')]:
            (folder/dst).write_bytes((prior/src).read_bytes())
        check_dependency(folder)
        model,tok,_=load_source()
        if model_hash(model)!=SOURCE:
            raise RuntimeError('source pin')
        report['labels']=labels(tok)
        val=evaluate(model,tok,'val')
        report['validation']=val
        dump(folder/'preheld.json',dict(cohort=COHORT,dependency=DEPENDENCY,labels=report['labels'],
             validation=val,judgment_gate=judgment_gate(val['summary']),utility_gate=utility_gate(val['summary']),
             training_steps=0))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=evaluate(model,tok,'held')
        frozen=model_hash(model)==SOURCE
        j=frozen and judgment_gate(val['summary']) and judgment_gate(held['summary'])
        u=frozen and utility_gate(val['summary']) and utility_gate(held['summary'])
        report.update(status='COMPLETED',held=held,source_unchanged=frozen,
                      bounded_native_judgment_gate=j,bounded_text_utility_diagnostic_gate=u,
                      bounded_teacher_readiness_gate=j and u)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        dump(folder/'report.json',report)


def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    check_dependency(folder)
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE or labels(tok)!=r['labels']:
        raise RuntimeError('cold source')
    held=evaluate(model,tok,'held')
    same=held==r['held'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=same,held=held,training_steps=0))
    if not same:
        raise RuntimeError('cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('check','run','cold'),required=True)
    p.add_argument('--output',type=Path)
    p.add_argument('--prior',type=Path)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='check':
        print(preflight())
        for s in FAMILIES:
            for row in cohort(s):
                for scope in SCOPES:
                    p,y,n=judge_prompt(row,scope,False)
                    q,z,w=judge_prompt(row,scope,True)
                    if y!=w or n!=z or p==q:
                        raise RuntimeError('label inversion')
                if row['utility']:
                    for scope in SCOPES:
                        if fact(row,scope,'a')[1]==fact(row,scope,'b')[1]:
                            raise RuntimeError('counterfactual world')
        return
    if a.output is None:
        raise RuntimeError('output required')
    if a.phase=='run':
        if a.prior is None:
            raise RuntimeError('prior archive required')
        run(a.output,a.prior)
    else:
        cold(a.output)


if __name__=='__main__':
    main()
