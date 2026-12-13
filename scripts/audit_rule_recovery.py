"""Independent dev343 saved-array/receipt audit; no model, tokenizer or gradient replay."""
import argparse,hashlib,json,math,random,re,struct,zipfile
from pathlib import Path
import numpy as np

RUN=49118146186
HEAD='c8de2f78fbb2a347233dae1f57da5455c5177c17'
COHORT='f3de76c7768e3831d3f0f3ef5feb735a74c4cd2b3bab6884a538e5e90e876add'
CONTRACT='dev343-staged-rule-recovery-v1'
STATE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
INITIAL='1e30d3482cc2d44320857e74c481997fc2276fbca03e9522821b98f0572e7806'
ARMS=('a','b','a-control','b-control')
SHAPES={'instruction':[64],'key.weight':[64,3072],'mix.bias':[64],'mix.weight':[64,128],'output.weight':[3072,64],'query.weight':[64,3072],'value.weight':[64,3072]}
NUMBERS={'practice':(2,7,10,15,18,23,26,31,34,39,42,47),'validation':(4,9,12,17,28,33,44,49),'held':(6,11,20,25,30,35,48,53,60,67,84,91)}
TEMPLATES={'practice':('Apply the invented operation Felnor to {n}. Return only the result word.','Input {n} for Felnor. Give just its result word.'),'validation':('What word does Felnor assign to integer {n}? Reply with the word only.','Evaluate Felnor({n}); output only the result word.'),'held':('For the operation named Felnor, state the single output word for {n}.','Run Felnor with input {n}. Respond using only the result word.')}
TEXT={'validation':(('Return the word glacier.','glacier'),('Write only the word compass.','compass'),('What is 2 plus 3? Return only the numeral.','5'),('What is 6 minus 2? Return only the numeral.','4')),'held':(('Output the word harbor.','harbor'),('Say only the word meadow.','meadow'),('What is 3 plus 4? Return only the numeral.','7'),('What is 9 minus 3? Return only the numeral.','6'))}
PINS={'report.json':'c6299b0cbd2e5af8f0567cf12658755e62f080f6518ef4a02c6d46a56b8b7de9','preheld.json':'c33a0085d05696057d48a690d67d97a08270d76516d91f1f7c98b0a4a63eba92','cold.json':'516211e92e8683d0dca6d295c039949416ca1636bb4432df68360089b72d76a3','field_metrics.safetensors':'c3fdae9dd07020e38c289bc5d51dc8c52c97daf51f4625efa375471b4948c246'}
WORDS=('cedar','maple')
SWAP=(2,7,18,23,34,39)
TOKEN_LABELS={'cedar':[2050,277,200020],'maple':[3726,282,200020]}
def check(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(s):return isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s) is not None
def unique_object(pairs):
    out={}
    for k,v in pairs:
        check(k not in out,'duplicate JSON key');out[k]=v
    return out
def array_state(b):
    check(len(b)>8,'safetensor header')
    size=struct.unpack('<Q',b[:8])[0];check(0<size<=65536 and size+8<len(b),'header size')
    hdr=json.loads(b[8:8+size],object_pairs_hook=unique_object);check(set(hdr)==set(SHAPES),'exact seven tensor names')
    data=memoryview(b)[8+size:];offset=0;arr={};h=hashlib.sha256()
    for k,v in sorted(hdr.items(),key=lambda x:x[1]['data_offsets']):
        a,e=v['data_offsets'];check(v['dtype']=='F32' and v['shape']==SHAPES[k] and type(a) is int and type(e) is int and a==offset and e-a==math.prod(v['shape'])*4 and e<=len(data),'exact contiguous FP32 tensor ABI')
        x=np.frombuffer(data[a:e],dtype='<f4').reshape(v['shape']);check(np.isfinite(x).all(),'finite checkpoint');arr[k]=x;offset=e
    check(offset==len(data),'complete payload')
    for k,x in sorted(arr.items()):
        h.update(k.encode()+b'\0'+sha(b'torch.float32'+json.dumps(list(x.shape)).encode()+x.tobytes()).encode()+b'\0')
    return h.hexdigest(),arr
def cohort(split):
    rows=[]
    for f,t in enumerate(TEMPLATES[split]):
        for n in NUMBERS[split]:
            labels={w:WORDS[(n%2)^int(w=='b')] for w in ('a','b')};controls={w:WORDS[(n%2)^int(w=='b')^int(n in SWAP)] for w in ('a','b')}
            rows.append(dict(id=f'{split}-{f}-{n}',family=f,kind='rule',number=n,prompt=t.format(n=n),labels=labels,controls=controls))
    for i,(prompt,word) in enumerate(TEXT.get(split,())):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',number=None,prompt=prompt,labels={'a':word,'b':word},controls={'a':word,'b':word}))
    return rows
def schedule(arm):
    check(arm in ARMS,'fixed arm');rows=cohort('practice');rng=random.Random(343);out=[]
    for epoch in range(2):
        order=list(range(24));rng.shuffle(order)
        for i in order:
            r=rows[i];out.append(dict(row=r['id'],epoch=epoch,wanted=r['controls' if arm.endswith('-control') else 'labels'][arm[0]]))
    return out
def correct(out,wanted):
    return out['terminated'] and re.fullmatch(re.escape(wanted)+'[.!]?',' '.join(out['text'].casefold().split())) is not None
def generation(o,source):
    inp=o['input_tokens'];t=o['tokens'];check(0<len(inp)<=240 and 0<len(t)<=16 and all(type(x) is int and 0<=x<200064 for x in inp+t),'token ABI')
    check(not any(x in source['eos'] for x in t[:-1]) and o['terminated']==(t[-1] in source['eos']) and o['processed_tokens']==len(t)*len(inp)+len(t)*(len(t)-1)//2,'generation termination/count')
def baseline(b,source):
    rows=b['rows'];wanted=cohort('validation');check(len(rows)==20,'complete baseline')
    summary=dict(rule=0,explicit_paired=0,text=0,text_retained=0,zero_exact=True,families={});count=0
    for r,w in zip(rows,wanted,strict=True):
        check({k:v for k,v in r.items() if k!='arms'}==w,'fixed validation row')
        a=r['arms'];check(set(a)==({'base','zero','explicit-a','explicit-b'} if w['kind']=='rule' else {'base','zero'}),'complete baseline arms')
        for o in a.values():generation(o,source);count+=1
        summary['zero_exact']&=a['base']==a['zero']
        if w['kind']=='text':
            summary['text']+=1;summary['text_retained']+=int(correct(a['base'],w['labels']['a']));continue
        ok=int(all(correct(a['explicit-'+k],w['labels'][k]) for k in ('a','b')))
        summary['rule']+=1;summary['explicit_paired']+=ok;f=summary['families'].setdefault(str(w['family']),[0,0]);f[0]+=ok;f[1]+=1
    gate=summary['zero_exact'] and summary['rule']>0 and summary['text']>0 and 8*summary['explicit_paired']>=7*summary['rule'] and summary['text']==summary['text_retained'] and all(4*a>=3*b for a,b in summary['families'].values())
    check(b['summary']==summary,'independent baseline summary')
    return gate,count
def read_zip(folder,pin):
    p=folder/f"github-actions-artifact-{pin['id']}.zip";check(p.stat().st_size==pin['bytes'],'ZIP length')
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==pin['sha256'],'ZIP digest')
    with zipfile.ZipFile(p) as z:
        names=z.namelist();check(len(names)==len(set(names)) and sum(m.file_size for m in z.infolist())<=32*1024**2 and z.testzip() is None,'ZIP CRC/member bounds')
        return {k:z.read(k) for k in names}
def arm_audit(pre,final,arm,old,prompts):
    members={'chain.json','epoch-1.safetensors','epoch-2.safetensors','initial.safetensors','material.safetensors','pretraining.json','report.json'}
    check(set(pre)==members and set(final)==members|{'cold.json'} and all(pre[k]==final[k] for k in members),'exact pre/final bytes')
    p=json.loads(final['pretraining.json']);r=json.loads(final['report.json']);chain=json.loads(final['chain.json']);c=json.loads(final['cold.json']);source=r['source']
    check(source==p['source'] and source['state_sha256']==STATE and source['revision']=='cfbefacb99257ffa30c83adab238a50856ac3083' and source['eos']==[200020,199999] and source['hidden_size']==3072 and source['parameters']==3836021760,'exact frozen source identity')
    check(p['contract']==r['contract']==CONTRACT and p['canceled_run']==49030866560 and p['cohort']==r['cohort']==COHORT and p['arm']==r['arm']==arm and p['profile']==r['profile'] and p['training_steps']==0 and r['training_steps']==48 and r['status']=='COMPLETED' and r['source_unchanged'] is True and not p['admission'] and not r['admission'],'exact original scope')
    gate,count=baseline(p['baseline'],source);check(gate is True and p['gate'] is True,'original prequalification gate')
    check(c==dict(cold_exact=True,report_sha256=sha(final['report.json']),baseline=p['baseline'],profile=p['profile'],final_state=r['final_state'],training_steps=0),'offline baseline/checkpoint receipt')
    for name,key in (('chain.json','chain_sha256'),('initial.safetensors','initial_sha256'),('material.safetensors','material_sha256'),('pretraining.json','pretraining_sha256')):
        check(sha(final[name])==r[key],'member hash '+name)
    check(r['epoch_sha256']==[sha(final[f'epoch-{i}.safetensors']) for i in (1,2)] and final['epoch-2.safetensors']==final['material.safetensors'],'exact checkpoint bytes')
    log=r['training'];want=schedule(arm);check(len(chain)==len(log['steps'])==len(want)==48 and log['before']==r['initial_state']==INITIAL and log['after']==r['final_state'],'fixed original schedule and endpoints')
    prev=INITIAL;deltas=[]
    for i,(l,s,w) in enumerate(zip(log['steps'],chain,want,strict=True)):
        check({k:l[k] for k in w}==w and s['index']==i and s['before']==prev and digest(s['after']) and prev!=s['after'] and s['target']==l['target']==TOKEN_LABELS[w['wanted']] and s['receipt']=={k:v for k,v in l.items() if k not in ('row','epoch','target','wanted')},'exact step/target/state binding')
        q=s['receipt'];prompt=s['prompt'];check(0<len(prompt)<=240 and all(type(x) is int and 0<=x<200064 for x in prompt) and prompts.setdefault(w['row'],prompt)==prompt,'stable saved practice prompt tokens')
        check(q['steps']==1 and q['source_parameters_updated']==0 and q['target_tokens']==len(s['target']) and s['lr']==.01 and s['clip']==1.,'original optimizer budget')
        check(all(math.isfinite(q[k]) for k in ('loss_before','loss_after','gradient_norm','clip_scale','residual_before','residual_after')) and q['gradient_norm']>0 and q['clip_scale']==min(1.,1./q['gradient_norm']) and min(q['loss_before'],q['loss_after'],q['residual_before'],q['residual_after'])>=0,'finite step receipts')
        prev=s['after'];deltas.append(q['loss_after']-q['loss_before'])
    check(prev==r['final_state'],'final state chain')
    arrays={};states={}
    for name,expected in (('initial.safetensors',INITIAL),('epoch-1.safetensors',chain[23]['after']),('epoch-2.safetensors',r['final_state']),('material.safetensors',r['final_state'])):
        h,a=array_state(final[name]);check(h==expected,'independently reconstructed checkpoint state '+name);states[name]=h;arrays[name]=a
    initial=arrays['initial.safetensors'];end=arrays['material.safetensors']
    def difference(x,y):
        return {k:dict(changed=int(np.count_nonzero(x[k]!=y[k])),elements=x[k].size,l2=float(np.linalg.norm(x[k].astype(np.float64)-y[k].astype(np.float64)))) for k in sorted(x)}
    historic=None
    if arm+'.safetensors' in old:
        h,a=array_state(old[arm+'.safetensors']);historic=dict(state=h,exact_bytes=old[arm+'.safetensors']==final['material.safetensors'],difference=difference(end,a))
    return dict(arm=arm,source=source,profile=r['profile'],baseline=p['baseline']['summary'],baseline_generations=count,training_steps=48,state_hashes=states,tensors_checked=28,parameter_count=794752,loss_descent=sum(d<0 for d in deltas),loss_equal=sum(d==0 for d in deltas),loss_ascent=sum(d>0 for d in deltas),mean_loss_delta=math.fsum(deltas)/48,epochs=[dict(descent=sum(d<0 for d in deltas[i:i+24]),mean_loss_delta=math.fsum(deltas[i:i+24])/24) for i in (0,24)],weight_change=difference(end,initial),historical_partial_comparison=historic)
def audit(folder,plan):
    check(sha(json.dumps([NUMBERS,TEMPLATES,TEXT,'Felnor',WORDS,SWAP,('base','zero',*ARMS),343,64,.125,.01,1.,2,16,PINS],sort_keys=True,separators=(',',':')).encode())==COHORT,'independent original cohort hash')
    check(plan['run']==RUN and plan['head']==HEAD and plan['scope'] in ('partial','all-arms'),'fixed recovery run')
    arms=plan['arms'];check(arms==[a for a in ARMS if a in arms] and bool(arms) and (plan['scope']!='all-arms' or arms==list(ARMS)),'fixed arm subset')
    names=['original-canceled-partial']+[f'dev343-arm-{prefix}{a}' for a in arms for prefix in ('pre-','')]
    pins={v['name']:v for v in plan['artifacts']};check(len(pins)==len(names)==len(plan['artifacts']) and set(pins)==set(names),'exact artifact set')
    files={k:read_zip(folder,pins[k]) for k in names}
    old=files['original-canceled-partial'];check(set(old)=={'a.safetensors','b.safetensors','pretraining.json'} and sha(old['pretraining.json'])=='5db2c02c1558f7bc25a518c6ecd34be64c67d27b02cefdfbeb16ae40b836ba72' and sha(old['a.safetensors'])=='857608fc66f0cca96aba6689e75ba688ead94ec038bde0a07a15ab20f4ba4a39' and sha(old['b.safetensors'])=='1db20f3ec8a076792c5fa9458c0e78185108341df562c38a5bb0067542d71455','immutable canceled partial')
    prompts={};results=[]
    for a in arms:results.append(arm_audit(files[f'dev343-arm-pre-{a}'],files[f'dev343-arm-{a}'],a,old,prompts))
    check(len({json.dumps(x['source'],sort_keys=True) for x in results})==1 and len({x['state_hashes']['material.safetensors'] for x in results})==len(arms) and len(prompts)==24,'common source and distinct complete arms')
    return dict(contract='dev343-independent-training-receipt-audit-v1',scope=plan['scope'],run=RUN,head=HEAD,cohort=COHORT,arms=results,training_steps=48*len(arms),unique_practice_prompt_bindings=len(prompts),saved_checkpoint_tensors=28*len(arms),all_four_arms_audited=len(arms)==4,model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,validation_held_assessment=False,admission=False,artifacts={k:{m:sha(v) for m,v in sorted(f.items())} for k,f in sorted(files.items())})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder,json.loads(a.plan.read_text())),sort_keys=True,indent=2,allow_nan=False)+'\n')
