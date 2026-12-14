"""Independent, complete native expert material store (offline, CPU).

A private full checkpoint, not a population admission. All state tensors and
native configuration/tokenizer assets belong to the child directory. No
parent weight files, links or delta fallback are used by restoration.
"""
import hashlib,json,re,shutil,tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .dialogue_learning import pin,require
from .environment import identifier
CONTRACT='full-native-expert-material-v1'
MAX_BYTES=16*1024**3
MAX_TENSOR_BYTES=3*1024**3
META={'config.json','generation_config.json','tokenizer.json','tokenizer_config.json',
      'special_tokens_map.json','added_tokens.json','tokenizer.model','vocab.json','merges.txt','LICENSE','NOTICE.md'}
REQUIRED={'config.json','generation_config.json','tokenizer_config.json'}

def hexsha(v):return type(v) is str and re.fullmatch('[a-f0-9]{64}',v) is not None
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def tensor_sha(t):
    x=t.detach().contiguous().cpu()
    h=hashlib.sha256();h.update(str(x.dtype).encode());h.update(json.dumps(list(x.shape)).encode())
    h.update(memoryview(x.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()
def state_sha(model):
    h=hashlib.sha256()
    for name,value in sorted(model.state_dict().items()):
        h.update(name.encode()+b'\0'+tensor_sha(value).encode()+b'\0')
    return h.hexdigest()
def frozen(model):
    require(not model.training and all(p.device.type=='cpu' and not p.requires_grad for p in model.parameters()),
            'frozen CPU native model required')
def entries(root):
    require(root.is_dir() and not root.is_symlink(),'owned material directory')
    paths=list(root.iterdir())
    require(all(p.is_file() and not p.is_symlink() for p in paths),'owned regular material files only')
    return {p.name for p in paths}
def verify(root,expected):
    root=Path(root)
    require(hexsha(expected) and root.is_dir() and not root.is_symlink()
            and {p.name for p in root.iterdir()}=={'manifest.json','metadata','weights'},'exact private material directory')
    p=root/'manifest.json'
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=4*1024**2,'bounded manifest')
    env=json.loads(p.read_bytes());m=env['manifest']
    require(set(env)=={'manifest','sha256'} and env['sha256']==expected and pin(m)==expected
            and m['contract']==CONTRACT and m['admission'] is False and m['training_authorized'] is False
            and m['full_material_owned'] is True and m['parent_weight_fallback'] is False
            and m['license_asset_present']==('LICENSE' in m['metadata'])
            and hexsha(m['state_sha256']) and hexsha(m['parent_state_sha256']),'exact complete material manifest')
    identifier(m['owner'])
    metadata=m['metadata'];weights=m['tensors']
    require(type(metadata) is dict and REQUIRED<=set(metadata)<=META
            and ('tokenizer.json' in metadata or 'tokenizer.model' in metadata)
            and entries(root/'metadata')==set(metadata),'complete local native metadata')
    require(type(weights) is dict and 1<=len(weights)<=4096,'bounded full state coverage')
    files=[]
    for n,e in sorted(weights.items()):
        require(type(n) is str and bool(n) and type(e) is dict and set(e)=={'file','file_sha256','file_bytes','tensor_sha256','dtype','shape','payload_bytes'}
                and re.fullmatch('[0-9]{4}\.safetensors',e['file']) is not None
                and hexsha(e['file_sha256']) and hexsha(e['tensor_sha256'])
                and type(e['payload_bytes']) is int and 0<e['payload_bytes']<=MAX_TENSOR_BYTES
                and type(e['file_bytes']) is int and e['payload_bytes']<=e['file_bytes']<=e['payload_bytes']+65536,
                'exact material tensor descriptor')
        files.append(e['file'])
    require(len(set(files))==len(files) and entries(root/'weights')==set(files)
            and sum(x['payload_bytes'] for x in weights.values())==m['payload_bytes']
            and m['payload_bytes']<=MAX_BYTES,'exact full material byte budget')
    # Verify all owned files before returning a manifest or modifying a model.
    for n,d in metadata.items():
        p=root/'metadata'/n
        require(hexsha(d) and p.stat().st_size<=128*1024**2 and file_sha(p)==d,'native metadata integrity')
    for e in weights.values():
        p=root/'weights'/e['file']
        require(p.stat().st_size==e['file_bytes'] and file_sha(p)==e['file_sha256'],'native weight integrity')
    return m

def stage(model,source,source_dir,output,*,owner,expected_state):
    """Write all native tensors and pinned non-weight assets as private files.

    Caller provides exact source provenance and independently instantiated
    child. The stage is never a proof of learned competence or admission.
    """
    identifier(owner);frozen(model)
    require(hexsha(expected_state) and hexsha(source['state_sha256'])
            and type(model).__name__==source['model_class'] and state_sha(model)==expected_state,'exact native child and source identity')
    output=Path(output);source_dir=Path(source_dir)
    require(not output.exists() and output.parent.is_dir(),'new material directory')
    metadata={k:v for k,v in source['files'].items() if k in META}
    require(REQUIRED<=set(metadata) and ('tokenizer.json' in metadata or 'tokenizer.model' in metadata),'exact source metadata coverage')
    state=model.state_dict()
    require(1<=len(state)<=4096 and all(isinstance(t,torch.Tensor) and t.device.type=='cpu' and t.layout==torch.strided
                    and 0<t.numel()*t.element_size()<=MAX_TENSOR_BYTES for t in state.values()),'native state tensor budget')
    total=sum(t.numel()*t.element_size() for t in state.values())
    require(total<=MAX_BYTES,'full material byte budget')
    tmp=Path(tempfile.mkdtemp(prefix='.native-material-',dir=output.parent))
    try:
        (tmp/'metadata').mkdir();(tmp/'weights').mkdir()
        for name,d in metadata.items():
            src=source_dir/name;dest=tmp/'metadata'/name
            require(src.is_file() and src.stat().st_size<=128*1024**2 and hexsha(d) and file_sha(src)==d,'exact source metadata')
            shutil.copyfile(src,dest)
            require(file_sha(dest)==d,'copied native metadata')
        tensors={}
        for i,(name,t) in enumerate(sorted(state.items())):
            t=t.detach().contiguous()
            flat=t.reshape(-1)
            if t.is_floating_point():
                require(all(bool(torch.isfinite(flat[j:j+1048576]).all()) for j in range(0,t.numel(),1048576)),'finite native tensor')
            file=f'{i:04d}.safetensors';dest=tmp/'weights'/file
            save_file({'tensor':t},str(dest))
            tensors[name]=dict(file=file,file_sha256=file_sha(dest),file_bytes=dest.stat().st_size,
                               tensor_sha256=tensor_sha(t),dtype=str(t.dtype),shape=list(t.shape),
                               payload_bytes=t.numel()*t.element_size())
        require(state_sha(model)==expected_state,'source instance unchanged by material staging')
        m=dict(contract=CONTRACT,owner=owner,model_class=source['model_class'],
               parent_state_sha256=source['state_sha256'],state_sha256=expected_state,
               source_repo=source['repo'],source_revision=source['revision'],metadata=metadata,tensors=tensors,
               license_asset_present='LICENSE' in metadata,
               payload_bytes=total,full_material_owned=True,parent_weight_fallback=False,
               training_authorized=False,admission=False)
        digest=pin(m)
        (tmp/'manifest.json').write_text(json.dumps({'manifest':m,'sha256':digest},sort_keys=True,ensure_ascii=False),encoding='utf-8')
        verify(tmp,digest)
        require(not output.exists(),'output appeared during staging')
        tmp.rename(output)
        return digest
    finally:
        if tmp.exists():shutil.rmtree(tmp)

def restore_into(model,root,expected):
    """Restore into a separately constructed disposable instance.

    All owned file hashes and exact state ABI checked before any weight write.
    If restoration fails, the caller must discard that disposable instance.
    No parent fallback or model download.
    """
    root=Path(root);m=verify(root,expected);frozen(model)
    require(type(model).__name__==m['model_class'],'exact native architecture')
    dest=model.state_dict()
    require(set(dest)==set(m['tensors']),'complete destination state coverage')
    for name,t in dest.items():
        e=m['tensors'][name]
        require(t.device.type=='cpu' and str(t.dtype)==e['dtype'] and list(t.shape)==e['shape']
                and t.numel()*t.element_size()==e['payload_bytes'],'exact native destination tensor ABI')
    with torch.no_grad():
        for name,t in sorted(dest.items()):
            e=m['tensors'][name];p=root/'weights'/e['file']
            require(file_sha(p)==e['file_sha256'],'native file unchanged before restore')
            saved=load_file(str(p),device='cpu')
            require(set(saved)=={'tensor'} and tensor_sha(saved['tensor'])==e['tensor_sha256']
                    and saved['tensor'].dtype==t.dtype and saved['tensor'].shape==t.shape,'exact material tensor')
            t.copy_(saved['tensor'])
    require(state_sha(model)==m['state_sha256'],'exact complete restored native state')
    return m

def restore_native(root,expected):
    """Reconstruct a supported full native expert solely from owned material."""
    from transformers import AutoConfig,AutoModelForCausalLM,AutoTokenizer,GenerationConfig
    root=Path(root);m=verify(root,expected)
    supported={
        ('Phi3ForCausalLM','microsoft/Phi-4-mini-instruct','cfbefacb99257ffa30c83adab238a50856ac3083'):'phi3',
        ('GraniteMoeForCausalLM','ibm-granite/granite-3.1-1b-a400m-instruct','0da7a48b0276d500ce5922fd2b33944091fc6c09'):'granitemoe'}
    key=(m['model_class'],m['source_repo'],m['source_revision'])
    require(key in supported,'pinned supported native architecture')
    metadata=root/'metadata'
    cfg=AutoConfig.from_pretrained(metadata,trust_remote_code=False,local_files_only=True)
    require(cfg.model_type==supported[key],'exact native model configuration')
    model=AutoModelForCausalLM.from_config(cfg,trust_remote_code=False,dtype=torch.bfloat16,attn_implementation='eager')
    model.eval().requires_grad_(False)
    model.generation_config=GenerationConfig.from_pretrained(metadata,local_files_only=True)
    tok=AutoTokenizer.from_pretrained(metadata,trust_remote_code=False,local_files_only=True)
    restore_into(model,root,expected)
    return model,tok,m

def restore_phi(root,expected):
    """Compatibility wrapper restricted to the pinned Phi architecture."""
    require(verify(root,expected)['model_class']=='Phi3ForCausalLM','Phi material required')
    return restore_native(root,expected)
