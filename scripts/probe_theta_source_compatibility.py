"""dev347: discover exact Theta source and LAPE coverage before any model execution.
No external code import, weight decoding, training, or population admission.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

REPO='weightspacelabs/theta-200M'
CODE='7953fb4206bb00522661e397c56a4da22c9bd74d'
SOURCE='https://github.com/weightspacelabs/theta'
PINNED_REVISION='1ca50ef01360affdefa2f704371f9d51ba7291d8'
PINNED_LAPE_CONFIG='4329e20491cbc5316718cf5aefb74ee56d650403607564e90349a0e015e15170'
PINNED_INDEX='b654ac413a57ae8324119bc1677ed066efb83c6dc8bc9f43325d25a91784d535'
CAP=8*1024**3
INDEX_CAP=128*1024**2
PRIOR_PINS={'a.safetensors':'38a4765f39a023f50bad85b5dfa5b99dd15cb8ed9699d0d29d1ab98e1a15abb2',
'b.safetensors':'0f254107958e331e19f61fd674ab0c982a1289825e73b4d38961e394ab8eac8b',
'a-control.safetensors':'76af628b13ee5e2129fb1de25a681f035b727171073111261b1b9616bfc9bdca',
'b-control.safetensors':'b6759752549a6511540f72299496f4c31327c909c95a80f48814b6b6ec5a8655'}
# Fixed reference schema: one real ResNet stem convolution, no task claim.
REFERENCE={'conv1.weight':(64,3,7,7)}
MANDATORY={'model/config.json','preprocessing/lape_config.json','preprocessing/lape_index.json',
           'preprocessing/lape.safetensors','README.md'}
SMALL={'config.json','model/config.json','model/model.safetensors.index.json',
       'preprocessing/lape_config.json','preprocessing/lape_index.json','README.md','LICENSE'}


def require(ok,message):
    if not ok:raise ValueError(message)


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1024**2):h.update(b)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n',encoding='utf-8')


def adapter_schema(path):
    require(path.name in PRIOR_PINS and sha(path)==PRIOR_PINS[path.name],'original adapter hash')
    size=path.stat().st_size
    with path.open('rb') as f:
        n=struct.unpack('<Q',f.read(8))[0]
        require(0<n<=1024**2 and 8+n<size,'safe tensor header bound')
        h=json.loads(f.read(n))
    out={};ranges=[]
    for k,v in h.items():
        if k=='__metadata__':continue
        shape=v['shape'];offset=v['data_offsets']
        require(v['dtype']=='F32' and isinstance(shape,list) and all(type(x) is int and x>0 for x in shape)
            and len(offset)==2 and all(type(x) is int for x in offset) and 0<=offset[0]<offset[1]<=size-8-n,
            'adapter tensor contract')
        count=1
        for d in shape:count*=d
        require(offset[1]-offset[0]==4*count,'adapter byte count')
        out[k]=tuple(shape);ranges.append(tuple(offset))
    ranges.sort()
    require(bool(out) and ranges[0][0]==0 and ranges[-1][1]==size-8-n
        and all(a[1]==b[0] for a,b in zip(ranges,ranges[1:])),'adapter complete data bounds')
    return out


def layer_name(key,shape):
    # Exact upstream lape.layer_string contract at pinned source commit.
    return f'name: {key}, shape: {tuple(shape)}'


def coverage(schema,index):
    rows=[dict(key=k,shape=list(v),lape=layer_name(k,v),present=layer_name(k,v) in index)
          for k,v in sorted(schema.items())]
    return dict(total=len(rows),covered=sum(r['present'] for r in rows),
                complete=bool(rows) and all(r['present'] for r in rows),rows=rows)


def allowed(name):
    return name in SMALL or name=='preprocessing/lape.safetensors' or name=='model/model.safetensors' or bool(
        re.fullmatch(r'model/model-\d{5}-of-\d{5}\.safetensors',name))


def inventory(info):
    require(info.id==REPO and re.fullmatch('[0-9a-f]{40}',info.sha or ''),'model identity')
    card=info.card_data
    require(card is not None and getattr(card,'license',None)=='mit','MIT license metadata')
    out={}
    for s in info.siblings:
        name=s.rfilename
        if not allowed(name):continue
        require(name not in out and type(s.size) is int and 0<s.size<=CAP,'file size or duplicate')
        lfs=s.lfs
        if lfs:
            require(re.fullmatch('[0-9a-f]{64}',lfs.sha256 or '') and lfs.size==s.size,'LFS metadata')
            digest={'sha256':lfs.sha256}
        else:
            require(re.fullmatch('[0-9a-f]{40}',s.blob_id or ''),'git blob metadata')
            digest={'git_blob_sha1':s.blob_id}
        out[name]=dict(bytes=s.size,**digest)
    require(MANDATORY<=set(out),'required checkpoint files')
    weights=[n for n in out if n.startswith('model/') and n.endswith('.safetensors')]
    require(bool(weights) and all('sha256' in out[n] for n in weights+['preprocessing/lape.safetensors']),'safe weights digest')
    require(sum(v['bytes'] for v in out.values())<=CAP,'snapshot size budget')
    require(all(v['bytes']<=INDEX_CAP for n,v in out.items() if n in SMALL),'metadata size budget')
    return out


def verify_file(path,entry):
    require(path.is_file() and path.stat().st_size==entry['bytes'],'downloaded size')
    if 'sha256' in entry:
        require(sha(path)==entry['sha256'],'downloaded SHA256')
    else:
        h=hashlib.sha1()
        h.update(f'blob {entry["bytes"]}\0'.encode())
        with path.open('rb') as f:
            while b:=f.read(1024**2):h.update(b)
        require(h.hexdigest()==entry['git_blob_sha1'],'downloaded git blob')
    return sha(path)


def index_rows(value):
    require(isinstance(value,list) and 0<len(value)<=2_000_000 and all(isinstance(s,str) and 0<len(s)<=4096 for s in value),
            'LAPE index contract')
    out=set(value)
    require(len(out)==len(value),'duplicate LAPE keys')
    return out


def bundled_lape_contract(lape,revision,config_digest,index_digest):
    # Observed release omits the newer declaration fields. The exact pinned
    # upstream resolver uses literal index keys, not those declaration fields.
    # This permits bundled lookup only; never authorizes generating vectors.
    require(revision==PINNED_REVISION and config_digest==PINNED_LAPE_CONFIG
        and index_digest==PINNED_INDEX,'exact inspected legacy checkpoint')
    require(set(lape)=={'api_model','dim','layer_prompt','producer_dim'}
        and lape['dim']==512 and lape['producer_dim']==4096
        and lape['api_model']=='qwen/qwen3-embedding-8b'
        and isinstance(lape['layer_prompt'],str) and lape['layer_prompt'].endswith('\nQuery:'),
        'inspected legacy LAPE fields')
    return dict(declared_lape_v1=False,bundled_exact_lookup_only=True,
                custom_embedding_producer_qualified=False)


def discover(prior,out):
    from huggingface_hub import HfApi,hf_hub_download
    schemas={name:adapter_schema(prior/name) for name in PRIOR_PINS}
    require(all(s==next(iter(schemas.values())) for s in schemas.values()),'matched adapter schema')
    api=HfApi()
    info=api.model_info(REPO,revision=PINNED_REVISION,files_metadata=True)
    require(info.sha==PINNED_REVISION,'pinned model revision')
    files=inventory(info)
    out.mkdir(parents=True,exist_ok=False)
    metadata={}
    for name in sorted(SMALL & set(files)):
        path=Path(hf_hub_download(REPO,name,revision=info.sha))
        metadata[name]=verify_file(path,files[name])
        dest=out/'metadata'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(path.read_bytes())
    index=index_rows(read(out/'metadata/preprocessing/lape_index.json'))
    lape=read(out/'metadata/preprocessing/lape_config.json')
    # Preserve exact discovered evidence before enforcing the source ABI.
    # Do not silently substitute upstream code defaults for checkpoint metadata.
    abi_ok=lape.get('string_format')=='lape-v1' and lape.get('dim')==512
    dump(out/'metadata-binding.json',dict(repo=REPO,revision=info.sha,code_revision=CODE,files=files,metadata_sha256=metadata,lape_abi_ok=abi_ok,lape_config=lape))
    lape_contract=bundled_lape_contract(lape,info.sha,metadata['preprocessing/lape_config.json'],metadata['preprocessing/lape_index.json'])
    if 'model/model.safetensors.index.json' in metadata:
        weightmap=read(out/'metadata/model/model.safetensors.index.json')['weight_map']
        require(set('model/'+v for v in weightmap.values())=={n for n in files if n.startswith('model/') and n.endswith('.safetensors')},'shard map')
    report=dict(contract='dev347-theta-source-compatibility-v1',status='COMPLETED',repo=REPO,
        revision=info.sha,code_repository=SOURCE,code_revision=CODE,license='mit',
        files=files,metadata_sha256=metadata,lape_index_rows=len(index),lape_config=lape,lape_contract=lape_contract,
        adapter_material_sha256=PRIOR_PINS,adapter_coverage=coverage(next(iter(schemas.values())),index),
        reference_coverage=coverage(REFERENCE,index),downloaded_model_weights=False,
        model_executed=False,training_steps=0,admission=False,assimilation_pass=False)
    dump(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ('revision','lape_index_rows','adapter_coverage','reference_coverage')},indent=2))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--prior',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    discover(a.prior,a.output)


if __name__=='__main__':main()
