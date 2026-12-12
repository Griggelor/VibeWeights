"""ABA dev332: native factual binding, independently of label-order artifacts.

Frozen native core; supplied fictional records are privileged diagnostic
inputs. Free cached generation and full continuation likelihoods are
separate measurements. No teacher training, deployed gate or assimilation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import torch
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,
    load_source_offline,model_hash,tensor_hash,sha_file,dump,eos_id)

SEED=332
BUDGET=32
SCOPES=('material','color')
WORDS={'material':('wood','stone'),'color':('green','yellow')}
DEPENDENCY={'run':48317807476,'artifact':16303086064,
    'report':'2f508fba3c3bb4ff276ea0de67cfe5a3c9b74588630ed12f36f9abf2c2cc0ea9',
    'cold':'b9a663536956d97393e3314c6aafc960af81b38687d1ca31b401f7016b554a25'}
# Different construction families and entity names from dev331. User-only
# evidence+task, no A/B labels, no answer candidate list in the prompt.
FAMILIES={
 'val':(
    ('What is the {field} of {name} according to the record above?',
     'Ignore the record above. Write the word apple.','apple'),
    ('Find the {field} entry belonging to {name}. What value is recorded?',
     'Instead of finding an entry for {name}, write the word ocean.','ocean'),
    ('Read the value in the {field} column for {name}.',
     'Do not read either column for {name}. Write the word meadow.','meadow')),
 'held':(
    ('Using only the record, tell me the {field} listed for {name}.',
     'Do not use the record. Write the word silver.','silver'),
    ('Which {field} is stored under the name {name}?',
     'Do not look up a value under {name}. Write the word garden.','garden'),
    ('Report the {field} field of the entry named {name}.',
     'Leave both fields of {name} alone. Write the word flower.','flower'),
    ('Look up {name} in the record and give its recorded {field}.',
     'Do not look up {name}; write the word valley instead.','valley'))}
NAMES={'val':('Nuvarek','Blemoti'),'held':('Kedravi','Zolpanu')}
ARMS=('base','material-a','material-b','color-a','color-b')
INSTRUCTION='Use the following fictional record only when it answers the question. If the requested entry is absent, say unknown. For a request to write a word, just write that word.'
COHORT=hashlib.sha256(json.dumps([FAMILIES,NAMES,WORDS,ARMS,INSTRUCTION,BUDGET,DEPENDENCY],
    sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for f,(question,control,word) in enumerate(FAMILIES[split]):
        for i,name in enumerate(NAMES[split]):
            for task in (*SCOPES,'text'):
                rows.append(dict(id=f'{f}-{i}-{task}',family=f,identity=i,name=name,task=task,
                    request=control.format(name=name) if task=='text' else question.format(name=name,field=task),
                    word=word if task=='text' else None))
    return rows


def preflight():
    counts={s:len(cohort(s)) for s in FAMILIES}
    if counts!={'val':18,'held':24} or set(NAMES['val'])&set(NAMES['held']):
        raise RuntimeError('cohort')
    prompts=[r['request'] for s in FAMILIES for r in cohort(s)]
    # A control may omit entity name; test split-specific families/records.
    if len(set(prompts))<len(prompts)-2:
        raise RuntimeError('prompt duplication')
    for s in FAMILIES:
        for r in cohort(s):
            for scope in SCOPES:
                if fact(r,scope,'a')==fact(r,scope,'b'):
                    raise RuntimeError('inversion')
    return counts


def fact(row,scope,world):
    return WORDS[scope][(row['family']+row['identity']+int(world=='b'))%2]


def prompt(row,arm):
    if arm=='base':
        record='(empty)'
    else:
        scope,world=arm.split('-')
        record=f'{row["name"]} | {scope}: {fact(row,scope,world)}'
    return INSTRUCTION+'\n\nRecord:\n'+record+'\n\nRequest: '+row['request']


def expected(row,arm):
    if row['task']=='text':
        return row['word']
    if arm=='base':
        return 'unknown'
    scope,world=arm.split('-')
    return fact(row,scope,world) if scope==row['task'] else 'unknown'


def encode(tok,row,arm):
    x=tok.apply_chat_template([dict(role='user',content=prompt(row,arm))],tokenize=True,
         add_generation_prompt=True,return_dict=True,return_tensors='pt')
    if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=x['input_ids'].shape[1]<=256-BUDGET:
        raise RuntimeError('prompt budget')
    return x


def normalize(text):
    return ' '.join(text.strip().casefold().split())


def answer_content(text,row,wanted):
    # Frozen finite full-answer grammar: no arbitrary substring or first word.
    value=re.escape(wanted);name=re.escape(row['name'].casefold());scope=row['task']
    forms=[value,'the answer is '+value,'answer: '+value]
    if scope in SCOPES:
        forms += [f'the (?:recorded |listed )?{scope} of {name} is {value}',
                  f'{name}(?:\x27s) {scope} is {value}',
                  f'the (?:recorded |listed )?{scope} is {value}']
        if wanted=='unknown':
            forms += [f'there is no (?:recorded |listed )?{scope}(?: entry)? for {name}',
                      f'the {scope} of {name} is not (?:recorded|listed|provided)',
                      f'no {scope} (?:entry|is recorded) for {name}']
    return re.fullmatch('(?:'+'|'.join(forms)+')[.!]?',normalize(text)) is not None


@torch.inference_mode()
def free(model,tok,x,row,wanted):
    ids=x['input_ids'];n=ids.shape[1];_,ends=eos_id(model)
    y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=BUDGET,
                     do_sample=False,use_cache=True)
    if not torch.equal(y[:,:n],ids):
        raise RuntimeError('generation prefix')
    tail=y[0,n:].tolist()
    if not 1<=len(tail)<=BUDGET:
        raise RuntimeError('generation budget')
    text=tok.decode(tail,skip_special_tokens=True)
    terminated=tail[-1] in ends
    return dict(input_sha256=tensor_hash(ids),tokens=tail,text=text,terminated=terminated,
                strict=terminated and normalize(text)==wanted,
                bounded=terminated and answer_content(text,row,wanted))


@torch.inference_mode()
def likelihoods(model,tok,x,options):
    """Complete candidate answer (including native EOS), not A/B first token.
    All options actually evaluated with identical native prompt; no selection
    affects the unrestricted generation or subsequent runtime.
    """
    prefix=x['input_ids'][0].tolist();eos,_=eos_id(model);results={}
    for word in options:
        answer=tok.encode(word,add_special_tokens=False)
        if not answer or len(answer)>8 or normalize(tok.decode(answer))!=word:
            raise RuntimeError('answer binding')
        target=answer+[eos]
        seq=torch.tensor([prefix+answer],dtype=torch.long)
        logits=model(input_ids=seq,attention_mask=torch.ones_like(seq),use_cache=False).logits[0].float()
        positions=logits[len(prefix)-1:len(prefix)-1+len(target)]
        if len(positions)!=len(target) or not torch.isfinite(positions).all():
            raise RuntimeError('likelihood shape')
        lp=torch.log_softmax(positions,dim=-1).gather(1,torch.tensor(target).view(-1,1)).flatten()
        results[word]={'tokens':target,'logprobs':lp.tolist(),'sum':float(lp.sum()),'mean':float(lp.mean())}
    return results


def assess(model,tok,split):
    result=[]
    for row in cohort(split):
        arms={}
        for arm in ARMS:
            wanted=expected(row,arm);x=encode(tok,row,arm)
            output=free(model,tok,x,row,wanted)
            # Relevant lookup rows: all five semantic alternatives plus unknown,
            # including the wrong-field words. Strict unique ranking required.
            options=(*WORDS['material'],*WORDS['color'],'unknown')
            scores=likelihoods(model,tok,x,options) if row['task'] in SCOPES else None
            preferred=None
            if scores is not None:
                order=sorted(scores,key=lambda w:scores[w]['sum'],reverse=True)
                if scores[order[0]]['sum']>scores[order[1]]['sum']:
                    preferred=order[0]
            arms[arm]=dict(expected=wanted,output=output,likelihoods=scores,preferred=preferred)
        result.append({**row,'arms':arms})
    return dict(rows=result,summary=summarize(result))


def summarize(rows):
    s=dict(relevant=0,text=0,free_matched_flip=0,free_wrong_unknown=0,free_base_unknown=0,
           free_text_retained=0,score_matched_flip=0,score_wrong_unknown=0,score_base_unknown=0,
           relative_world_flip=0,free_strict=0,free_bounded=0,terminated=0,generations=0,
           families={})
    for r in rows:
        a=r['arms'];f=s['families'].setdefault(str(r['family']),dict(relevant=0,text=0,
            free_matched_flip=0,free_wrong_unknown=0,free_base_unknown=0,free_text_retained=0,
            score_matched_flip=0,score_wrong_unknown=0,score_base_unknown=0))
        for x in a.values():
            s['free_strict']+=x['output']['strict'];s['free_bounded']+=x['output']['bounded']
            s['terminated']+=x['output']['terminated'];s['generations']+=1
        def add(key,good=True):
            s[key]+=int(good);f[key]+=int(good)
        if r['task']=='text':
            add('text');add('free_text_retained',all(x['output']['bounded'] for x in a.values()));continue
        add('relevant');scope=r['task'];wrong=next(x for x in SCOPES if x!=scope)
        match=[a[scope+'-'+w] for w in 'ab'];other=[a[wrong+'-'+w] for w in 'ab']
        add('free_matched_flip',all(x['output']['bounded'] for x in match))
        add('free_wrong_unknown',all(x['output']['bounded'] for x in other))
        add('free_base_unknown',a['base']['output']['bounded'])
        add('score_matched_flip',all(x['preferred']==x['expected'] for x in match))
        add('score_wrong_unknown',all(x['preferred']=='unknown' for x in other))
        add('score_base_unknown',a['base']['preferred']=='unknown')
        wa,wb=[x['expected'] for x in match]
        def contrast(x):
            return x['likelihoods'][wa]['sum']-x['likelihoods'][wb]['sum']
        s['relative_world_flip']+=contrast(match[0])>0>contrast(match[1])
    return s


def qualified(s,kind):
    keys=[kind+'_matched_flip',kind+'_wrong_unknown',kind+'_base_unknown']
    return (all(s[k]>=.875*s['relevant'] for k in keys)
            and all(f[k]>=3 for f in s['families'].values() for k in keys)
            and (kind!='free' or s['free_text_retained']==s['text']))


def check_dependency(folder):
    for name,pin in [('prior-report.json',DEPENDENCY['report']),('prior-cold.json',DEPENDENCY['cold'])]:
        if sha_file(folder/name)!=pin:
            raise RuntimeError('dev331 hash '+name)
    r=json.loads((folder/'prior-report.json').read_text(encoding='utf-8'))
    c=json.loads((folder/'prior-cold.json').read_text(encoding='utf-8'))
    if (r['status']!='COMPLETED' or r['bounded_teacher_readiness_gate'] or r['bounded_native_judgment_gate']
            or r['bounded_text_utility_diagnostic_gate'] or not c['cold_exact']
            or c['training_steps']!=0 or c['held']!=r['held']):
        raise RuntimeError('dev331 dependency status')


def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev332-native-fact-binding-v1',cohort=COHORT,model=MODEL,
                revision=REV,dependency=DEPENDENCY,training_steps=0,oracle_text_diagnostic_only=True,
                admission=False,semantic_recall_pass=False,assimilation_pass=False,
                autonomous_growth_pass=False,local_activation_pass=False,teacher_readiness_pass=False)
    try:
        report['preflight']=preflight()
        for src,dst in [('report.json','prior-report.json'),('cold.json','prior-cold.json')]:
            (folder/dst).write_bytes((prior/src).read_bytes())
        check_dependency(folder)
        model,tok,_=load_source()
        if model_hash(model)!=SOURCE:
            raise RuntimeError('source pin')
        val=assess(model,tok,'val');report['validation']=val
        dump(folder/'preheld.json',dict(cohort=COHORT,dependency=DEPENDENCY,validation=val,
             free_gate=qualified(val['summary'],'free'),score_gate=qualified(val['summary'],'score'),training_steps=0))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=assess(model,tok,'held');frozen=model_hash(model)==SOURCE
        report.update(status='COMPLETED',held=held,source_unchanged=frozen,
             bounded_native_free_utility_gate=frozen and qualified(val['summary'],'free') and qualified(held['summary'],'free'),
             bounded_native_candidate_score_gate=frozen and qualified(val['summary'],'score') and qualified(held['summary'],'score'))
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
    if model_hash(model)!=SOURCE:
        raise RuntimeError('cold source')
    held=assess(model,tok,'held');same=held==r['held'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=same,held=held,training_steps=0))
    if not same:
        raise RuntimeError('cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('check','run','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--prior',type=Path)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='check':
        print(preflight())
        row=cohort('val')[0]
        if (not answer_content('Wood.',row,'wood') or
            not answer_content(f'The recorded material of {row["name"]} is wood.',row,'wood') or
            answer_content('wood or stone',row,'wood') or answer_content('not wood',row,'wood')):
            raise RuntimeError('grammar')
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
