"""dev348: exact pinned Theta CPU reference-tensor roundtrip; not assimilation."""
import argparse
import hashlib
import json
from pathlib import Path
import probe_theta_source_compatibility as discovery

CONTRACT='dev348-theta-reference-roundtrip-v1'
PINS={
    'config.json':{'bytes':110,'sha256':'2a89eb34d448f22d9832545ac3268d98dccdc65919d43df2cb0ad271b8699b59'},
    'model/config.json':{'bytes':41,'sha256':'3414d57c9febcd84e1485aa9ef6be6df58cd1f34dc2bc3bf9462e55c7a5ca39d'},
    'model/model.safetensors':{'bytes':864820232,'sha256':'b0cf54a408762e83673edb3308c3c2f752a840911eecf8090d5d78cdd1c12bbc'},
    'preprocessing/lape_config.json':{'bytes':440,'sha256':discovery.PINNED_LAPE_CONFIG},
    'preprocessing/lape_index.json':{'bytes':117610114,'sha256':discovery.PINNED_INDEX},
    'preprocessing/lape.safetensors':{'bytes':1628102752,'sha256':'cec11468762c75ee42fb50ecc1a275e3705b546671613ec472113d44dc173178'}}
SEED=348
KEY='conv1.weight'
SHAPE=(64,3,7,7)
require=discovery.require


def checkpoint(path):
    require(path.is_dir() and path.name==discovery.PINNED_REVISION,'snapshot revision directory')
    for name,pin in PINS.items():
        discovery.verify_file(path/name,pin)
    lape=discovery.read(path/'preprocessing/lape_config.json')
    discovery.bundled_lape_contract(lape,discovery.PINNED_REVISION,
        discovery.sha(path/'preprocessing/lape_config.json'),discovery.sha(path/'preprocessing/lape_index.json'))
    require(discovery.read(path/'model/config.json')=={'d_model':1024,'num_layers':8},'exact theta config')
    return lape


def prepare(out):
    from huggingface_hub import snapshot_download
    p=Path(snapshot_download(discovery.REPO,revision=discovery.PINNED_REVISION,
         allow_patterns=list(PINS)))
    checkpoint(p)
    out.write_text(str(p)+'\n',encoding='utf-8')
    print('Verified exact checkpoint',discovery.PINNED_REVISION)


def vector_digest(t):
    x=t.detach().cpu().contiguous()
    h=hashlib.sha256()
    h.update(str(x.dtype).encode()+b'\0'+repr(tuple(x.shape)).encode()+b'\0')
    h.update(x.view(__import__('torch').uint8).numpy().tobytes())
    return h.hexdigest()


def state_digest(state):
    h=hashlib.sha256()
    for name,t in sorted(state.items()):
        h.update(name.encode()+b'\0'+vector_digest(t).encode()+b'\0')
    return h.hexdigest()


def reference():
    import torch
    from torch import nn
    # Fresh deterministic reference tensor, not a trained ResNet or learned skill.
    torch.manual_seed(SEED)
    m=nn.Module()
    m.add_module('conv1',nn.Conv2d(3,64,7,stride=2,padding=3,bias=False))
    return m.eval().requires_grad_(False)


def validate(source,derived):
    import torch
    require(list(source)==list(derived)==[KEY],'reference tensor names')
    s,d=source[KEY],derived[KEY]
    require(tuple(s.shape)==tuple(d.shape)==SHAPE and s.dtype==d.dtype==torch.float32
        and bool(torch.isfinite(s).all()) and bool(torch.isfinite(d).all()),'reconstructed tensor ABI')


def metrics(a,b):
    import torch
    a,b=a.detach().double(),b.detach().double()
    err=(b-a).norm();norm=a.norm()
    require(bool(torch.isfinite(err)) and bool(torch.isfinite(norm)) and float(norm)>0,'relative metric')
    bn=b.norm()
    return dict(relative_l2=float(err/norm),mse=float((b-a).square().mean()),
        cosine=float((a*b).sum()/(norm*bn)) if float(bn)>0 else None,
        max_abs=float((b-a).abs().max()),reference_norm=float(norm),candidate_norm=float(bn))


def behavior(source,derived):
    import torch
    import torch.nn.functional as F
    validate(source,derived)
    rng=torch.Generator().manual_seed(SEED+1)
    x=torch.randn(8,3,16,16,generator=rng)
    y=F.conv2d(x,source[KEY],stride=2,padding=3)
    z=F.conv2d(x,derived[KEY],stride=2,padding=3)
    zero=torch.zeros_like(z)
    return dict(inputs_sha256=vector_digest(x),reference_sha256=vector_digest(y),
        reconstructed_sha256=vector_digest(z),output_shape=list(y.shape),
        reconstructed=metrics(y,z),zero_control=metrics(y,zero))


def authentic_lape(path):
    import torch
    from safetensors import safe_open
    rows=discovery.read(path/'preprocessing/lape_index.json')
    text=discovery.layer_name(KEY,SHAPE)
    index=discovery.index_rows(rows)
    require(text in index,'exact reference LAPE key')
    row=rows.index(text)
    with safe_open(str(path/'preprocessing/lape.safetensors'),framework='pt',device='cpu') as f:
        require(set(f.keys())=={'embeddings'},'bundle tensor set')
        view=f.get_slice('embeddings')
        require(tuple(view.get_shape())==(len(rows),512),'bundle shape')
        vector=view[row:row+1].squeeze(0).clone()
    require(vector.ndim==1 and vector.numel()==512 and bool(torch.isfinite(vector).all())
        and float(vector.float().norm())>0,'authentic finite vector')
    return vector,dict(key=text,row=row,rows=len(rows),sha256=vector_digest(vector),dtype=str(vector.dtype))


def load(path):
    import torch
    from theta import ThetaModel,WeightSpacePipeline
    from theta.pipeline_weight_space import PIPELINE_CONFIG
    lape=checkpoint(path)
    model,receipt=ThetaModel.from_pretrained(path,local_files_only=True,use_safetensors=True,
        output_loading_info=True)
    require(all(not receipt.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')),
        'strict theta state load')
    model=model.to(device='cpu',dtype=torch.float32).eval().requires_grad_(False)
    require(all(not p.requires_grad and p.device.type=='cpu' and p.dtype==torch.float32 for p in model.parameters()),
        'frozen CPU source')
    pipe=WeightSpacePipeline(model=model,lape_config=lape,lape_store=None,**PIPELINE_CONFIG,use_amp=False)
    return pipe


def execute(path,out,cold=False):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    pipe=load(path)
    before=state_digest(pipe.model.state_dict())
    a=reference()
    source={k:v.detach().clone() for k,v in a.state_dict().items()}
    vec,lape=authentic_lape(path);signals={KEY:vec}
    enc=pipe.encode(a,lape=signals,batch_size=1)
    require(len(enc.latents)==1 and tuple(enc.latents[0].shape)==(2048,128)
        and bool(torch.isfinite(enc.latents[0]).all()),'latent ABI')
    latent={'window_000':enc.latents[0].detach().cpu().contiguous().clone()}
    derived=pipe.decode(enc,lape=signals,batch_size=1).state_dict
    validate(source,derived)
    require(state_digest(a.state_dict())==state_digest(source) and state_digest(pipe.model.state_dict())==before,
        'frozen source mutation')
    if not cold:
        save_file(source,str(out/'source.safetensors'))
        save_file({k:v.detach().cpu().contiguous().clone() for k,v in derived.items()},str(out/'reconstructed.safetensors'))
        save_file(latent,str(out/'latents.safetensors'))
        save_file({'lape':vec.contiguous()},str(out/'lape.safetensors'))
    else:
        stored=load_file(str(out/'source.safetensors'))
        saved_latent=load_file(str(out/'latents.safetensors'))
        saved_derived=load_file(str(out/'reconstructed.safetensors'))
        saved_lape=load_file(str(out/'lape.safetensors'))
        require(state_digest(stored)==state_digest(source) and state_digest(saved_latent)==state_digest(latent)
            and state_digest(saved_derived)==state_digest(derived) and torch.equal(saved_lape['lape'],vec),
            'exact saved material cold binding')
        decoded=pipe.decode(EncodedModel(latents=[saved_latent['window_000']],state_dict=stored),
            lape={KEY:saved_lape['lape']},batch_size=1).state_dict
        require(state_digest(decoded)==state_digest(derived),'saved latent decode exact')
        require(state_digest(pipe.model.state_dict())==before,'cold frozen decoder')
    report=dict(contract=CONTRACT,status='COMPLETED',revision=discovery.PINNED_REVISION,
        code_revision=discovery.CODE,pins=PINS,theta_state_sha256=before,
        theta_parameters=sum(p.numel() for p in pipe.model.parameters()),
        lape=lape,source_state_sha256=state_digest(source),reconstructed_state_sha256=state_digest(derived),
        latent_state_sha256=state_digest(latent),weight_metrics=metrics(source[KEY],derived[KEY]),
        behavior=behavior(source,derived),material_sha256={n:discovery.sha(out/n) for n in
            ('source.safetensors','reconstructed.safetensors','latents.safetensors','lape.safetensors')},
        source_and_theta_unchanged=True,training_steps=0,admission=False,
        semantic_gain_pass=False,assimilation_pass=False,reference_only=True,
        original_adapter_lape_qualified=False)
    return report


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','run','cold'))
    p.add_argument('--snapshot-file',type=Path,required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.phase=='prepare':
        prepare(a.snapshot_file);return
    require(a.output is not None,'output path')
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        discovery.dump(a.output/'report.json',execute(path,a.output))
    else:
        saved=discovery.read(a.output/'report.json');actual=execute(path,a.output,cold=True)
        exact=actual==saved
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact reference report')


if __name__=='__main__':main()
