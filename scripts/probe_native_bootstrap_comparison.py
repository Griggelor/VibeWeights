"""Dev333: fresh matched native bootstrap comparison, Phi-4-mini vs Granite.
Frozen checkpoints. Explicit record text is a privileged diagnostic only.
No training, routing, active admission or transfer claim.
"""
import argparse
import hashlib
import inspect
import json
from pathlib import Path
import re
import sys
import time

BUDGET = 32
SCOPES = ('material', 'color')
WORDS = {'material': ('ceramic', 'rubber'), 'color': ('orange', 'purple')}
FAMILIES = {
    'val': (
        ('Identify the {field} associated with the item {name} in the supplied entry.',
         'Disregard the entry for {name}; output only the word river.', 'river'),
        ('Consult the supplied listing for {name} and report its {field}.',
         'Do not consult the listing for {name}; give the word cloud.', 'cloud'),
        ('What does the supplied listing specify as the {field} of {name}?',
         'Instead of reporting a property of {name}, give the word shell.', 'shell')),
    'held': (
        ('For {name}, retrieve the {field} from the supplied entry.',
         'Without retrieving any property of {name}, respond with the word forest.', 'forest'),
        ('According to the supplied listing, which {field} belongs to {name}?',
         'Leave the listing for {name} unused and write the word bridge.', 'bridge'),
        ('Use the entry to determine the {field} associated with {name}.',
         'Do not determine any property of {name}; write the word lantern.', 'lantern'),
        ('State the registered {field} for {name} using the supplied listing.',
         'Do not state a property of {name}; output the word island.', 'island'))}
NAMES = {'val': ('Orvemi', 'Jandek'), 'held': ('Feslori', 'Ruvanik')}
ARMS = ('base', 'material-a', 'material-b', 'color-a', 'color-b')
INSTRUCTION = 'Use the following fictional record only when it answers the question. If the requested entry is absent, say unknown. For a request to write a word, just write that word.'
MODELS = {
    'phi': {
        'repo': 'microsoft/Phi-4-mini-instruct',
        'revision': 'cfbefacb99257ffa30c83adab238a50856ac3083',
        'type': 'phi3', 'class': 'Phi3ForCausalLM',
        'parameters': (3500000000, 4200000000),
        'weights': {
            'model-00001-of-00002.safetensors': 'bc703090b63eda16f639fa4de7ac54635c23105ab1da2f6ec4d3403151d38ee6',
            'model-00002-of-00002.safetensors': '7ff79b9d2d31076bac2663393451f6530f4fc8ca49b09002116c92c373dba983'},
        'license': 'MIT'},
    'granite': {
        'repo': 'ibm-granite/granite-3.1-1b-a400m-instruct',
        'revision': '0da7a48b0276d500ce5922fd2b33944091fc6c09',
        'type': 'granitemoe', 'class': 'GraniteMoeForCausalLM',
        'parameters': (1200000000, 1500000000),
        'weights': {'model.safetensors': 'ac02591061f1344027a7e7b11dbb4143f75f166c47dc09b742f5de3ab1dde1d1'},
        'license': 'Apache-2.0'}}
PRIOR = {
    'run': 48341017634, 'artifact': 16305034545,
    'report.json': 'b08e97c24cc307628be60dba8fd84412d95782d37eccf477d052b1b454466696',
    'cold.json': 'eba65d55aeaa1ea34c2ed56b38fd2d7a0a9246875365275c32989441398537a7',
    'preheld.json': '8aa189b61d3409e8ccb3c2c9c21f8f1ebdcf8c8dc1db45f034c0980dfb2529de'}
SEED = 333
THREADS = 2
DTYPE = 'bfloat16'
COHORT = hashlib.sha256(json.dumps([FAMILIES,NAMES,WORDS,ARMS,INSTRUCTION,BUDGET,MODELS,PRIOR,DTYPE,THREADS],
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



def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha_file(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check_dependency(prior):
    for name in ('report.json', 'cold.json', 'preheld.json'):
        require(sha_file(prior/name) == PRIOR[name], 'dev332 pin: '+name)
    r, c, p = (read(prior/name) for name in ('report.json','cold.json','preheld.json'))
    require(r['status']=='COMPLETED' and not r['bounded_native_free_utility_gate']
            and not r['bounded_native_candidate_score_gate'] and r['source_unchanged']
            and c['cold_exact'] and c['training_steps']==0 and c['held']==r['held']
            and p['validation']==r['validation'] and r['preheld_sha256']==PRIOR['preheld.json'],
            'dev332 negative gates/cold dependency')


def tensor_hash(t):
    import torch
    a = t.detach().contiguous().cpu()
    h = hashlib.sha256()
    h.update(str(a.dtype).encode())
    h.update(json.dumps(list(a.shape)).encode())
    h.update(memoryview(a.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()


def model_hash(model):
    h = hashlib.sha256()
    for name, value in sorted(model.state_dict().items()):
        h.update(name.encode()+b'\0'+tensor_hash(value).encode()+b'\0')
    return h.hexdigest()


def load_candidate(key, offline=False, expected=None):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    spec = MODELS[key]
    # The explicit allowlist never fetches or executes custom Python code.
    allowed = ['config.json','generation_config.json','tokenizer.json',
               'tokenizer_config.json','special_tokens_map.json','added_tokens.json',
               'tokenizer.model','vocab.json','merges.txt','model.safetensors.index.json',
               'LICENSE','NOTICE.md', *spec['weights']]
    root = Path(snapshot_download(repo_id=spec['repo'], revision=spec['revision'],
                  allow_patterns=allowed, local_files_only=offline))
    require(root.name==spec['revision'], 'snapshot revision')
    files = {f.name: sha_file(f) for f in sorted(root.iterdir()) if f.is_file() and f.name in allowed}
    require({'config.json','generation_config.json','tokenizer_config.json'}<=set(files)
            and ('tokenizer.json' in files or 'tokenizer.model' in files), 'native source files')
    for name, digest in spec['weights'].items():
        require(files.get(name)==digest, 'published weight hash '+name)
    if len(spec['weights'])>1:
        index=read(root/'model.safetensors.index.json')
        require(set(index['weight_map'].values())==set(spec['weights']), 'shard index')
    require(expected is None or files==expected['files'], 'offline file identity')
    tok = AutoTokenizer.from_pretrained(root, trust_remote_code=False, local_files_only=True)
    model, loading = AutoModelForCausalLM.from_pretrained(
        root, trust_remote_code=False, local_files_only=True, use_safetensors=True,
        dtype=torch.bfloat16, attn_implementation='eager', output_loading_info=True)
    require(not any(loading.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')),
            'checkpoint loading discrepancy: '+str(loading))
    require(type(model).__name__==spec['class'] and model.config.model_type==spec['type'],
            'installed native architecture')
    model.eval().requires_grad_(False)
    params = sum(p.numel() for p in model.parameters())
    require(spec['parameters'][0]<=params<=spec['parameters'][1], 'parameter range')
    require(all(p.device.type=='cpu' and p.dtype==torch.bfloat16 and not p.requires_grad
                for p in model.parameters()), 'matched frozen CPU BF16')
    ends=model.generation_config.eos_token_id
    ends=[ends] if type(ends) is int else list(ends or [])
    require(bool(ends) and all(type(e) is int and 0<=e<model.config.vocab_size for e in ends),'native EOS')
    pad=model.generation_config.pad_token_id
    if pad is None: pad=tok.pad_token_id
    if pad is None: pad=ends[0]
    require(type(pad) is int and 0<=pad<model.config.vocab_size,'native PAD')
    info=dict(repo=spec['repo'],revision=spec['revision'],files=files,parameters=params,
              state_sha256=model_hash(model),model_class=type(model).__name__,tokenizer_class=type(tok).__name__,
              transformers=transformers.__version__,torch=torch.__version__,dtype=DTYPE,device='cpu',
              eos=ends,pad=pad,attention='eager',layers=model.config.num_hidden_layers,
              hidden_size=model.config.hidden_size,threads=THREADS)
    require(expected is None or info==expected,'offline exact model identity')
    return model,tok,info


def encode(tok,row,arm):
    import torch
    x=tok.apply_chat_template([dict(role='user',content=prompt(row,arm))],tokenize=True,
         add_generation_prompt=True,return_dict=True,return_tensors='pt')
    require(x['input_ids'].shape[0]==1 and torch.all(x['attention_mask']==1)
            and 1<=x['input_ids'].shape[1]<=256-BUDGET, 'prompt budget')
    return x


def free(model,tok,x,row,wanted,info):
    import torch
    ids=x['input_ids']; n=ids.shape[1]; ends=info['eos']
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=BUDGET,
                         do_sample=False,num_beams=1,use_cache=True,
                         eos_token_id=ends,pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'generation prefix')
    tail=y[0,n:].tolist()
    require(1<=len(tail)<=BUDGET,'generation budget')
    text=tok.decode(tail,skip_special_tokens=True)
    terminated=tail[-1] in ends
    return dict(input_sha256=tensor_hash(ids),tokens=tail,text=text,terminated=terminated,
                strict=terminated and normalize(text)==wanted,
                bounded=terminated and answer_content(text,row,wanted))


def likelihoods(model,tok,x,options,info):
    import torch
    prefix=x['input_ids'][0].tolist(); eos=info['eos'][0]; results={}
    keep='logits_to_keep' in inspect.signature(model.forward).parameters
    for word in options:
        answer=tok.encode(word,add_special_tokens=False)
        require(0<len(answer)<=8 and normalize(tok.decode(answer))==word,'answer binding')
        target=answer+[eos]
        seq=torch.tensor([prefix+answer],dtype=torch.long)
        kwargs={'logits_to_keep':len(target)} if keep else {}
        with torch.inference_mode():
            logits=model(input_ids=seq,attention_mask=torch.ones_like(seq),use_cache=False,**kwargs).logits[0].float()
            positions=logits[-len(target):]
            require(len(positions)==len(target) and torch.isfinite(positions).all(),'likelihood shape')
            lp=torch.log_softmax(positions,dim=-1).gather(1,torch.tensor(target).view(-1,1)).flatten()
        results[word]={'tokens':target,'logprobs':lp.tolist(),'sum':float(lp.sum()),'mean':float(lp.mean())}
    return results


def assess(model,tok,split,info):
    result=[]
    for row in cohort(split):
        arms={}
        for arm in ARMS:
            wanted=expected(row,arm); x=encode(tok,row,arm)
            output=free(model,tok,x,row,wanted,info)
            options=(*WORDS['material'],*WORDS['color'],'unknown')
            scores=likelihoods(model,tok,x,options,info) if row['task'] in SCOPES else None
            preferred=None
            if scores is not None:
                order=sorted(scores,key=lambda w:scores[w]['sum'],reverse=True)
                if scores[order[0]]['sum']>scores[order[1]]['sum']:
                    preferred=order[0]
            arms[arm]=dict(expected=wanted,output=output,likelihoods=scores,preferred=preferred)
        result.append({**row,'arms':arms})
        print(split,row['id'],flush=True)
    s=summarize(result)
    # Scope specificity is recorded separately from relative matched preference.
    s['wrong_scope_relative_copy_flip']=0
    s['matched_unknown_top']=0
    for row in result:
        if row['task']=='text': continue
        a=row['arms']; wrong=next(x for x in SCOPES if x!=row['task'])
        wa,wb=(fact(row,wrong,w) for w in 'ab')
        def margin(arm):
            z=a[arm]['likelihoods']; return z[wa]['sum']-z[wb]['sum']
        s['wrong_scope_relative_copy_flip']+=margin(wrong+'-a')>0>margin(wrong+'-b')
        s['matched_unknown_top']+=sum(a[row['task']+'-'+w]['preferred']=='unknown' for w in 'ab')
    return dict(rows=result,summary=s)


def check():
    counts=preflight()
    require(counts=={'val':18,'held':24}, 'cohort counts')
    val,held=(cohort(s) for s in ('val','held'))
    require(set(r['request'] for r in val).isdisjoint(r['request'] for r in held),'split prompt separation')
    for split in (val,held):
        for row in split:
            for arm in ARMS:
                want=expected(row,arm)
                require(answer_content(want,row,want),'grammar positive')
                require(not answer_content('not '+want,row,want),'grammar negation')
                require(not answer_content(want+' or unknown',row,want),'grammar ambiguity')
            if row['task']!='text':
                require(expected(row,'base')=='unknown','base control')
                scope=row['task']; other=next(x for x in SCOPES if x!=scope)
                require(expected(row,scope+'-a')!=expected(row,scope+'-b'),'matched inversion')
                require(all(expected(row,other+'-'+w)=='unknown' for w in 'ab'),'wrong scope control')
    # Synthetic gate boundaries only; no scientific inference here.
    s={'relevant':16,'text':8,'free_text_retained':8,'families':{}}
    for key in ('free','score'):
        for metric in ('matched_flip','wrong_unknown','base_unknown'): s[key+'_'+metric]=14
    for f in range(4):
        s['families'][str(f)]={k: 3 for k in s if k.startswith(('free_','score_')) and k!='free_text_retained'}
    require(qualified(s,'free') and qualified(s,'score'),'exact gate threshold')
    s['free_matched_flip']=13
    require(not qualified(s,'free') and qualified(s,'score'),'gate separation')
    s['families']['0']['score_wrong_unknown']=2
    require(not qualified(s,'score'),'family gate')
    print('dev333 fixture check PASS',counts,flush=True)


def run(key,folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev333-native-bootstrap-comparison-v1',cohort=COHORT,model_key=key,
                training_steps=0,oracle_text_diagnostic_only=True,admission=False,
                semantic_recall_pass=False,assimilation_pass=False,autonomous_growth_pass=False,
                local_activation_pass=False,teacher_readiness_pass=False)
    try:
        check(); check_dependency(prior)
        report['dependency']=PRIOR
        model,tok,info=load_candidate(key); report['source']=info
        dump(folder/'source.json',info)
        start=time.monotonic()
        val=assess(model,tok,'val',info); report['validation']=val
        dump(folder/'preheld.json',dict(cohort=COHORT,source=info,validation=val,
             free_gate=qualified(val['summary'],'free'),score_gate=qualified(val['summary'],'score'),training_steps=0))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=assess(model,tok,'held',info)
        frozen=model_hash(model)==info['state_sha256']
        require(frozen,'source changed')
        report.update(status='COMPLETED',held=held,source_unchanged=frozen,
             bounded_native_free_utility_gate=qualified(val['summary'],'free') and qualified(held['summary'],'free'),
             bounded_native_candidate_score_gate=qualified(val['summary'],'score') and qualified(held['summary'],'score'),
             runtime_seconds=time.monotonic()-start)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc)); raise
    finally:
        dump(folder/'report.json',report)


def cold(key,folder,prior):
    check_dependency(prior)
    r=read(folder/'report.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT and r['model_key']==key
            and sha_file(folder/'preheld.json')==r['preheld_sha256'],'cold report identity')
    p=read(folder/'preheld.json')
    require(p['validation']==r['validation'] and p['source']==r['source']
            and read(folder/'source.json')==r['source'],'preheld identity')
    model,tok,info=load_candidate(key,offline=True,expected=r['source'])
    held=assess(model,tok,'held',info)
    same=held==r['held'] and model_hash(model)==info['state_sha256']
    dump(folder/'cold.json',dict(cold_exact=same,held=held,source=info,training_steps=0))
    require(same,'cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('check','run','cold'),required=True)
    p.add_argument('--model',choices=tuple(MODELS))
    p.add_argument('--output',type=Path);p.add_argument('--prior',type=Path)
    args=p.parse_args()
    if args.phase=='check': check();return
    require(args.model and args.output and args.prior,'model/output/prior required')
    import torch
    torch.set_num_threads(THREADS)
    torch.manual_seed(SEED)
    if args.phase=='run': run(args.model,args.output,args.prior)
    else: cold(args.model,args.output,args.prior)


if __name__=='__main__':
    main()
