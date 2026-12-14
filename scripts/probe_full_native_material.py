"""Actual independent full native Granite material technical proof.
No learning. Full material stays on runner disk; upload evidence only.
"""
import argparse,json,shutil,hashlib
from pathlib import Path
from vibeweights.native_full_material import stage,verify,restore_native,state_sha
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import dump
CONTRACT='dev506-actual-full-native-material-v1'
PROMPTS=('What is the capital of Italy? Answer in one short sentence.',
         'A ball is at rest on a table. What balances its weight? Answer briefly.')
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(506)
def responses(m,t,ends,pad):
    import torch
    out=[]
    for q in PROMPTS:
        x=t.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True,
                                return_dict=True,return_tensors='pt')
        ids=x['input_ids'];n=ids.shape[1]
        with torch.inference_mode():
            y=m.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=64,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=ends,pad_token_id=pad)
        require(torch.equal(y[:,:n],ids),'native exact prefix')
        tail=y[0,n:].tolist();require(0<len(tail)<=64,'native output bound')
        out.append(dict(question=q,prefix_sha256=tensor_hash(ids),tokens=tail,text=t.decode(tail,skip_special_tokens=True),
                        terminated=tail[-1] in ends))
    return out
def materialize(output,material):
    from huggingface_hub import snapshot_download
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('granite',offline=True)
    state=model_hash(m);require(state==info['state_sha256']==state_sha(m),'same native state digest')
    before=responses(m,t,info['eos'],info['pad'])
    root=Path(snapshot_download(repo_id=info['repo'],revision=info['revision'],local_files_only=True))
    payload=sum(x.numel()*x.element_size() for x in m.state_dict().values())
    require(shutil.disk_usage(material.parent).free>=payload+512*1024**2,'full owned material disk budget')
    digest=stage(m,info,root,material,owner='granite-clone-506',expected_state=state)
    manifest=verify(material,digest)
    require(manifest['payload_bytes']==payload and model_hash(m)==state,'complete state and immutable parent')
    shutil.copyfile(material/'manifest.json',output/'manifest.json')
    dump(output/'report.json',dict(contract=CONTRACT,status='MATERIAL_STAGED',source=info,manifest_sha256=digest,
                owned_payload_bytes=payload,owned_file_bytes=sum(x['file_bytes'] for x in manifest['tensors'].values()),
                state_tensor_count=len(manifest['tensors']),parent_responses=before,source_unchanged=True,
                training_steps=0,admission=False,full_material_uploaded=False))
def cold(output,material):
    setup()
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='MATERIAL_STAGED','exact staged proof')
    m,t,manifest=restore_native(material,r['manifest_sha256'])
    require(model_hash(m)==r['source']['state_sha256']==manifest['state_sha256'],'exact independent native restore')
    out=responses(m,t,r['source']['eos'],r['source']['pad'])
    require(out==r['parent_responses'] and model_hash(m)==manifest['state_sha256'],'exact native response and state parity')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=hashlib.sha256((output/'report.json').read_bytes()).hexdigest(),
              manifest_sha256=r['manifest_sha256'],state_sha256=manifest['state_sha256'],
              responses=out,training_steps=0,admission=False,parent_weight_fallback=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','stage','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--material',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('granite')
    elif a.phase=='stage':materialize(a.output,a.material)
    else:cold(a.output,a.material)
