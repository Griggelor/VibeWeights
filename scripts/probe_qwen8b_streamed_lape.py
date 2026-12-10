"""dev363: native frozen Qwen3 8B with exact layer-wise CPU residency.
New explicit transport, not a quantization or a waiver of dev350.
"""
import argparse
import hashlib
import os
from pathlib import Path
import probe_theta_source_compatibility as theta
import probe_theta_local_lape_source as producer
import probe_theta_local_lape_qualification as qualified
from probe_theta_reference_roundtrip import vector_digest,state_digest

CONTRACT='dev363-qwen8b-streamed-lape-reference-v1'
require=theta.require


def aggregate(hashes):
    h=hashlib.sha256()
    for k,v in sorted(hashes.items()):h.update(k.encode()+b'\0'+v.encode()+b'\0')
    return h.hexdigest()


class TensorStream:
    """Native module hooks only; one complete group resident, original bytes verified."""
    def __init__(self,model,groups,getter):
        import torch
        self.model=model;self.groups=tuple(groups);self.getter=getter
        self.original=dict(model.named_parameters())
        require(all(p.device.type=='meta' and not p.requires_grad for p in self.original.values()),'frozen meta placeholders')
        self.by_group={g:[] for g in groups};self.owners={}
        for name,p in self.original.items():
            matches=[g for g in self.groups if name.startswith(g+'.')]
            require(len(matches)==1,'unique native group '+name)
            self.by_group[matches[0]].append(name)
            parent,leaf=name.rsplit('.',1)
            self.owners[name]=(model.get_submodule(parent),leaf)
        require(all(self.by_group.values()),'complete group map')
        self.active=None;self.loaded={};self.hashes={};self.visits=[];self.handles=[]
        self.max_group_bytes=0

    def _set(self,name,value):
        owner,leaf=self.owners[name];setattr(owner,leaf,value)

    def before(self,group):
        import torch
        require(self.active is None and not self.loaded and len(self.visits)<len(self.groups)
                and self.groups[len(self.visits)]==group,'native group order')
        self.active=group
        try:
            for name in self.by_group[group]:
                t=self.getter(name)
                p=self.original[name]
                require(t.device.type=='cpu' and t.dtype==p.dtype and t.shape==p.shape,'native tensor ABI '+name)
                h=vector_digest(t)
                require(name not in self.hashes or self.hashes[name]==h,'reloaded original tensor '+name)
                self.hashes[name]=h
                self.loaded[name]=h
                self._set(name,torch.nn.Parameter(t,requires_grad=False))
            count=sum(self.original[n].numel()*self.original[n].element_size() for n in self.loaded)
            self.max_group_bytes=max(self.max_group_bytes,count)
            require(count<=2*1024**3,'fixed resident parameter group limit')
        except BaseException:
            self.release(check=False)
            raise

    def release(self,check=True):
        if self.active is None:return
        group=self.active
        valid=True
        try:
            if check:
                valid=all(vector_digest(getattr(self.owners[n][0],self.owners[n][1]))==h for n,h in self.loaded.items())
        finally:
            for n in self.loaded:self._set(n,self.original[n])
            self.loaded.clear();self.active=None
        if check:
            require(valid,'frozen native group mutation')
            self.visits.append(group)

    def __enter__(self):
        for g in self.groups:
            module=self.model.get_submodule(g)
            self.handles.append(module.register_forward_pre_hook(lambda module,args,g=g:self.before(g)))
            self.handles.append(module.register_forward_hook(lambda module,args,out:self.release(),always_call=True))
        return self

    def __exit__(self,*exc):
        try:self.release(check=False)
        finally:
            for h in self.handles:h.remove()
            self.handles.clear()

    def begin(self):
        require(self.active is None and not self.loaded,'clean stream start')
        self.visits=[]

    def end(self):
        require(tuple(self.visits)==self.groups and self.active is None and not self.loaded
            and set(self.hashes)==set(self.original) and all(p.device.type=='meta' for p in self.model.parameters()),
            'complete native forward and exact release')
        return aggregate(self.hashes)


def build(root):
    import torch
    from transformers import AutoConfig,AutoModel
    from transformers.models.qwen3.modeling_qwen3 import Qwen3RotaryEmbedding
    from safetensors import safe_open
    cfg=AutoConfig.from_pretrained(root,trust_remote_code=False,local_files_only=True)
    require(cfg.model_type=='qwen3' and cfg.num_hidden_layers==36 and cfg.hidden_size==4096,'exact native config')
    with torch.device('meta'):
        model=AutoModel.from_config(cfg,trust_remote_code=False,torch_dtype=torch.bfloat16,attn_implementation='eager')
    # Only nonpersistent rotary frequencies are generated from config, on CPU.
    model.rotary_emb=Qwen3RotaryEmbedding(config=cfg,device=torch.device('cpu'))
    model.eval().requires_grad_(False)
    require(type(model).__name__=='Qwen3Model' and all(p.dtype==torch.bfloat16 and p.device.type=='meta'
        for p in model.parameters()) and all(b.device.type=='cpu' for b in model.buffers()),'frozen native BF16 meta model')
    weights=theta.read(root/'model.safetensors.index.json')['weight_map']
    params=dict(model.named_parameters())
    require(set(weights)==set(params) and len(weights)==398,'exact native checkpoint key set')
    actual={}
    for filename in sorted(set(weights.values())):
        with safe_open(str(root/filename),framework='pt',device='cpu') as f:
            for k in f.keys():
                require(k not in actual and k in params and tuple(f.get_slice(k).get_shape())==tuple(params[k].shape),'exact shard tensor shape')
                actual[k]=filename
    require(actual==weights,'exact shard mapping')
    def get(name):
        # Clone one tensor, close mapping before next group. No full model retained.
        with safe_open(str(root/weights[name]),framework='pt',device='cpu') as f:
            return f.get_tensor(name).clone()
    groups=('embed_tokens',*(f'layers.{i}' for i in range(36)),'norm')
    return model,TensorStream(model,groups,get)


def execute(paths):
    import torch
    import transformers
    from transformers import AutoTokenizer
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    require(transformers.__version__=='4.57.1','pinned native version')
    require(paths['pins_sha256']==theta.sha(qualified.PINS_PATH),'prepared manifest identity')
    p=qualified.pins();root=Path(paths['producer']);bundle=Path(paths['theta'])
    qualified.check_snapshot(root,p['revision'],p['files'])
    qualified.check_snapshot(bundle,p['theta']['revision'],p['theta']['files'])
    torch.set_num_threads(2);torch.manual_seed(363);torch.use_deterministic_algorithms(True)
    lape=theta.read(bundle/'preprocessing/lape_config.json')
    theta.bundled_lape_contract(lape,p['theta']['revision'],theta.sha(bundle/'preprocessing/lape_config.json'),
        theta.sha(bundle/'preprocessing/lape_index.json'))
    refs,positions,ref_hashes=qualified.reference_vectors(bundle)
    tok=AutoTokenizer.from_pretrained(root,trust_remote_code=False,local_files_only=True,padding_side='left')
    model,stream=build(root)
    outputs=[];records=[];source_hash=None
    with stream,torch.inference_mode():
        for key in producer.REFERENCES:
            text=lape['layer_prompt']+key
            batch=tok(text,add_special_tokens=True,truncation=False,return_tensors='pt')
            ids=qualified.token_contract(batch)
            stream.begin()
            out=model(**batch,use_cache=False,return_dict=True)
            h=stream.end()
            require(source_hash is None or h==source_hash,'same exact native source all prompts')
            source_hash=h
            raw=qualified.last_pool(out.last_hidden_state,batch['attention_mask'])[0].float().cpu().contiguous().clone()
            require(raw.numel()==4096 and bool(torch.isfinite(raw).all()),'native output')
            outputs.append(raw)
            records.append(dict(key=key,prompt=text,input_ids=ids,raw_sha256=vector_digest(raw),groups=len(stream.visits)))
            print('reference',len(records),'of',len(producer.REFERENCES),flush=True)
    raw=torch.stack(outputs);normalized=torch.stack([qualified.normalized_prefix(x) for x in outputs])
    matrix=(normalized.double()@refs.double().T).tolist()
    screen=producer.evaluate_similarity(matrix)
    material={'raw':raw,'normalized':normalized,'reference':refs}
    # Recheck source files after native forwards; no source mutation.
    qualified.check_snapshot(root,p['revision'],p['files'])
    report=dict(contract=CONTRACT,status='COMPLETED',pins_sha256=theta.sha(qualified.PINS_PATH),
        source_revision=p['revision'],source_state_sha256=source_hash,source_unchanged=True,
        source_tensor_sha256=stream.hashes,parameters=sum(x.numel() for x in model.parameters()),
        native_groups=len(stream.groups),max_resident_parameter_group_bytes=stream.max_group_bytes,
        device='cpu',precision='bf16',execution='native-layerwise-residency',
        torch=torch.__version__,transformers=transformers.__version__,reference_rows=positions,
        reference_raw_sha256=ref_hashes,records=records,similarity=matrix,screen=screen,
        material_state_sha256=state_digest(material),training_steps=0,
        custom_lape_qualified=False,provider_equivalence_qualified=False,full_resident_parity_qualified=False,admission=False)
    return report,material


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    p.add_argument('--paths',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    from safetensors.torch import save_file,load_file
    paths=theta.read(a.paths)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        r,m=execute(paths)
        save_file(m,str(a.output/'reference-vectors.safetensors'))
        r['material_file_sha256']=theta.sha(a.output/'reference-vectors.safetensors')
        theta.dump(a.output/'report.json',r)
    else:
        saved=theta.read(a.output/'report.json')
        require(saved['contract']==CONTRACT and saved['material_file_sha256']==theta.sha(a.output/'reference-vectors.safetensors'),'cold material pin')
        r,m=execute(paths)
        r['material_file_sha256']=saved['material_file_sha256']
        actual=load_file(str(a.output/'reference-vectors.safetensors'))
        exact=r==saved and state_digest(actual)==state_digest(m)
        theta.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=theta.sha(a.output/'report.json'),
            actual=r,screen_passed=r['screen']['passed'],custom_lape_qualified=False,admission=False))
        require(exact,'exact streamed cold')


if __name__=='__main__':main()
