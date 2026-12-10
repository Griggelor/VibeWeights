"""dev350: local-only pinned LAPE reference reproduction; no custom vectors yet."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as theta
import probe_theta_local_lape_source as producer
from probe_theta_reference_roundtrip import vector_digest,state_digest

CONTRACT='dev350-local-lape-reference-qualification-v1'
PINS_PATH=Path(__file__).resolve().parents[1]/'evidence/v08-aba-theta-local-lape-producer-pins.json'
require=theta.require


def pins():
    p=theta.read(PINS_PATH)
    require(p['contract']=='dev350-local-lape-producer-pins-v1' and p['repo']==producer.REPO
        and p['revision']==producer.REVISION and p['theta']['repo']==theta.REPO
        and p['theta']['revision']==theta.PINNED_REVISION,'producer pins identity')
    require(producer.MANDATORY<=set(p['files']) and all(producer.allowed(n) for n in p['files'])
        and sum(v['bytes'] for n,v in p['files'].items() if n.endswith('.safetensors'))==15134634568,
        'producer exact file set')
    return p


def check_snapshot(root,revision,files):
    require(root.is_dir() and root.name==revision,'immutable snapshot directory')
    for n,p in files.items():theta.verify_file(root/n,p)


def prepare(out):
    from huggingface_hub import snapshot_download
    p=pins()
    a=Path(snapshot_download(p['repo'],revision=p['revision'],allow_patterns=list(p['files'])))
    b=Path(snapshot_download(p['theta']['repo'],revision=p['theta']['revision'],allow_patterns=list(p['theta']['files'])))
    check_snapshot(a,p['revision'],p['files'])
    check_snapshot(b,p['theta']['revision'],p['theta']['files'])
    theta.dump(out,dict(producer=str(a),theta=str(b),pins_sha256=theta.sha(PINS_PATH)))


def normalized_prefix(vector):
    import torch
    require(isinstance(vector,torch.Tensor) and vector.ndim==1 and vector.numel()>=512 and
        bool(torch.isfinite(vector).all()),'embedding vector ABI')
    v=vector[:512].float()
    require(float(v.norm())>0,'nonzero prefix')
    return v/v.norm()


def reference_vectors(root):
    import torch
    from safetensors import safe_open
    rows=theta.read(root/'preprocessing/lape_index.json')
    index=theta.index_rows(rows)
    require(all(s in index for s in producer.REFERENCES),'exact bundled reference keys')
    positions=[rows.index(s) for s in producer.REFERENCES]
    with safe_open(str(root/'preprocessing/lape.safetensors'),framework='pt',device='cpu') as f:
        require(set(f.keys())=={'embeddings'},'bundle tensor set')
        v=f.get_slice('embeddings')
        require(tuple(v.get_shape())==(len(rows),512),'bundle shape')
        refs=[v[i:i+1].squeeze(0).clone() for i in positions]
    return torch.stack([normalized_prefix(x) for x in refs]),positions,[vector_digest(x) for x in refs]


def token_contract(batch):
    # The exact audited tokenizer postprocessor appends <|endoftext|> 151643,
    # distinct from the config's eos_token_id 151645. Do not append another EOS.
    import torch
    ids,mask=batch['input_ids'],batch['attention_mask']
    require(ids.ndim==mask.ndim==2 and ids.shape==mask.shape and ids.shape[0]==1
        and 1<=ids.shape[1]<=256 and bool((mask==1).all()) and int(ids[0,-1])==151643,
        'exact pinned unpadded tokenizer suffix')
    return ids[0].tolist()


def last_pool(states,mask):
    import torch
    require(states.ndim==3 and states.shape[:2]==mask.shape and states.shape[-1]==4096
        and bool((mask[:,-1]==1).all()),'last-token pool ABI')
    return states[:,-1,:]


def execute(paths,device):
    import torch
    import transformers
    from transformers import AutoModel,AutoTokenizer
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode required')
    require(transformers.__version__=='4.57.1','pinned embedding environment transformers')
    require(device in ('cpu','cuda') and (device!='cuda' or torch.cuda.is_available()),'explicit available device; no fallback')
    require(paths['pins_sha256']==theta.sha(PINS_PATH),'prepared manifest identity')
    p=pins();root=Path(paths['producer']);bundle=Path(paths['theta'])
    check_snapshot(root,p['revision'],p['files'])
    check_snapshot(bundle,p['theta']['revision'],p['theta']['files'])
    torch.set_num_threads(2);torch.manual_seed(350)
    torch.use_deterministic_algorithms(True)
    lape=theta.read(bundle/'preprocessing/lape_config.json')
    theta.bundled_lape_contract(lape,p['theta']['revision'],
        theta.sha(bundle/'preprocessing/lape_config.json'),theta.sha(bundle/'preprocessing/lape_index.json'))
    refs,positions,ref_hashes=reference_vectors(bundle)
    tok=AutoTokenizer.from_pretrained(root,trust_remote_code=False,local_files_only=True,padding_side='left')
    model,receipt=AutoModel.from_pretrained(root,trust_remote_code=False,local_files_only=True,
        use_safetensors=True,torch_dtype=torch.bfloat16,attn_implementation='eager',output_loading_info=True)
    require(all(not receipt.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')),
        'strict local producer state load')
    model=model.to(device).eval().requires_grad_(False)
    require(type(model).__name__=='Qwen3Model' and all(not x.requires_grad and x.dtype==torch.bfloat16 for x in model.parameters()),
        'frozen BF16 model')
    before=state_digest(model.state_dict())
    outputs=[];records=[]
    with torch.inference_mode():
        for key in producer.REFERENCES:
            text=lape['layer_prompt']+key
            batch=tok(text,add_special_tokens=True,truncation=False,return_tensors='pt')
            ids=token_contract(batch)
            batch={k:v.to(device) for k,v in batch.items()}
            out=model(**batch,use_cache=False,return_dict=True)
            raw=last_pool(out.last_hidden_state,batch['attention_mask'])[0].float().cpu().contiguous().clone()
            require(raw.numel()==4096 and bool(torch.isfinite(raw).all()),'producer output')
            outputs.append(raw)
            records.append(dict(key=key,prompt=text,input_ids=ids,raw_sha256=vector_digest(raw)))
    raw=torch.stack(outputs)
    normalized=torch.stack([normalized_prefix(x) for x in outputs])
    matrix=(normalized.double()@refs.double().T).tolist()
    screen=producer.evaluate_similarity(matrix)
    require(state_digest(model.state_dict())==before,'frozen producer mutation')
    material={'raw':raw,'normalized':normalized,'reference':refs}
    report=dict(contract=CONTRACT,status='COMPLETED',pins_sha256=theta.sha(PINS_PATH),
        source_revision=p['revision'],source_state_sha256=before,source_unchanged=True,
        parameters=sum(x.numel() for x in model.parameters()),device=device,torch=torch.__version__,
        transformers=transformers.__version__,hip=torch.version.hip,cuda=torch.version.cuda,
        reference_rows=positions,reference_raw_sha256=ref_hashes,records=records,similarity=matrix,
        screen=screen,material_state_sha256=state_digest(material),training_steps=0,
        custom_lape_qualified=False,provider_equivalence_qualified=False,admission=False)
    return report,material


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','run','cold'))
    p.add_argument('--paths',type=Path,required=True)
    p.add_argument('--output',type=Path)
    p.add_argument('--device',choices=('cpu','cuda'))
    a=p.parse_args()
    if a.phase=='prepare':
        prepare(a.paths);return
    require(a.output is not None and a.device is not None,'explicit output and device')
    from safetensors.torch import save_file,load_file
    paths=theta.read(a.paths)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        r,m=execute(paths,a.device)
        save_file(m,str(a.output/'reference-vectors.safetensors'))
        r['material_file_sha256']=theta.sha(a.output/'reference-vectors.safetensors')
        theta.dump(a.output/'report.json',r)
        require(r['screen']['passed'],'reference screen FAIL; preserve report')
    else:
        saved=theta.read(a.output/'report.json')
        require(saved['screen']['passed'] and saved['material_file_sha256']==theta.sha(a.output/'reference-vectors.safetensors'),
            'pre-cold successful screen and material binding')
        r,m=execute(paths,a.device)
        r['material_file_sha256']=saved['material_file_sha256']
        actual=load_file(str(a.output/'reference-vectors.safetensors'))
        exact=r==saved and state_digest(actual)==state_digest(m)
        theta.dump(a.output/'cold.json',dict(cold_exact=exact,screen_passed=r['screen']['passed'],
            report_sha256=theta.sha(a.output/'report.json'),training_steps=0,custom_lape_qualified=False,
            provider_equivalence_qualified=False,admission=False))
        require(exact,'offline cold exact reference screen')


if __name__=='__main__':main()
