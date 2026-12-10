"""dev349: immutable local LAPE producer source inventory, no 8B execution."""
import argparse
import re
from pathlib import Path
import probe_theta_source_compatibility as theta

REPO='Qwen/Qwen3-Embedding-8B'
# Tokenizer revision identified in exact inspected upstream LAPE source.
# Use as candidate full model revision; not a claim of original service equivalence.
REVISION='1d8ad4ca9b3dd8059ad90a75d4983776a23d44af'
CONTRACT='dev349-local-lape-source-v1'
MANDATORY={'config.json','model.safetensors.index.json','tokenizer.json',
           'tokenizer_config.json','README.md','LICENSE'}
SMALL=MANDATORY|{'vocab.json','merges.txt','special_tokens_map.json','added_tokens.json',
                 '1_Pooling/config.json','modules.json','config_sentence_transformers.json'}
CAP=20*1024**3
META_CAP=64*1024**2
# Distinct known reference roles, all exact strings independently found in dev347 index.
REFERENCES=(
    'name: conv1.weight, shape: (64, 3, 7, 7)',
    'name: bn1.running_mean, shape: (64,)',
    'name: fc.weight, shape: (1000, 512)',
    'name: layer4.1.bn2.running_var, shape: (512,)',
    'name: model.layers.0.self_attn.q_proj.weight, shape: (3072, 3072)',
    'name: model.layers.0.mlp.down_proj.weight, shape: (3072, 8192)',
    'name: model.embed_tokens.weight, shape: (32000, 4096)')
# Predeclared technical screening, not proof of provider-equivalent vectors.
COSINE_MIN=.98
MATCH_MARGIN=.005
require=theta.require


def allowed(name):
    return name in SMALL or bool(re.fullmatch(r'model-\d{5}-of-\d{5}\.safetensors',name))


def inventory(info):
    require(info.id==REPO and info.sha==REVISION,'exact producer candidate revision')
    require(info.card_data is not None and getattr(info.card_data,'license',None)=='apache-2.0',
            'producer license')
    out={}
    for s in info.siblings:
        name=s.rfilename
        if not allowed(name):continue
        require(name not in out and type(s.size) is int and 0<s.size<=CAP,'producer file bound')
        if s.lfs:
            require(re.fullmatch('[0-9a-f]{64}',s.lfs.sha256 or '') and s.lfs.size==s.size,'producer LFS metadata')
            digest={'sha256':s.lfs.sha256}
        else:
            require(re.fullmatch('[0-9a-f]{40}',s.blob_id or ''),'producer git metadata')
            digest={'git_blob_sha1':s.blob_id}
        out[name]=dict(bytes=s.size,**digest)
    require(MANDATORY<=set(out),'producer mandatory files')
    shards={n for n in out if n.endswith('.safetensors')}
    require(len(shards)==4 and all('sha256' in out[n] for n in shards),'exact safe shard count')
    require(sum(v['bytes'] for v in out.values())<=CAP and
        sum(v['bytes'] for n,v in out.items() if n in SMALL)<=META_CAP,'producer resource bound')
    return out


def evaluate_similarity(matrix):
    """Fixed matched-vs-wrong reference screen. Input is measured cosine matrix."""
    import math
    n=len(REFERENCES)
    require(len(matrix)==n and all(len(r)==n and all(math.isfinite(x) and -1.000001<=x<=1.000001 for x in r)
                for r in matrix),'similarity matrix ABI')
    rows=[]
    for i,r in enumerate(matrix):
        match=r[i]
        wrong=max(x for j,x in enumerate(r) if j!=i)
        margin=match-wrong
        rows.append(dict(reference=REFERENCES[i],match=match,strongest_wrong=wrong,margin=margin,
                         passed=match>=COSINE_MIN and margin>=MATCH_MARGIN))
    return dict(passed=all(r['passed'] for r in rows),rows=rows,
                cosine_min=COSINE_MIN,match_margin=MATCH_MARGIN)


def discover(out):
    from huggingface_hub import HfApi,hf_hub_download
    info=HfApi().model_info(REPO,revision=REVISION,files_metadata=True)
    files=inventory(info)
    out.mkdir(parents=True,exist_ok=False)
    metadata={}
    for name in sorted(SMALL & set(files)):
        p=Path(hf_hub_download(REPO,name,revision=REVISION))
        metadata[name]=theta.verify_file(p,files[name])
        dest=out/'metadata'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(p.read_bytes())
    config=theta.read(out/'metadata/config.json')
    require(config.get('model_type')=='qwen3' and config.get('hidden_size')==4096,'producer architecture')
    index=theta.read(out/'metadata/model.safetensors.index.json')
    require(set(index['weight_map'].values())=={n for n in files if n.endswith('.safetensors')},'exact shard map')
    report=dict(contract=CONTRACT,status='COMPLETED',repo=REPO,revision=REVISION,
        license='apache-2.0',files=files,metadata_sha256=metadata,
        theta_revision=theta.PINNED_REVISION,theta_index_sha256=theta.PINNED_INDEX,
        reference_keys=list(REFERENCES),cosine_min=COSINE_MIN,match_margin=MATCH_MARGIN,
        output_dim=4096,theta_prefix_dim=512,weight_bytes=sum(v['bytes'] for n,v in files.items() if n.endswith('.safetensors')),
        producer_executed=False,provider_equivalence_qualified=False,custom_lape_qualified=False,
        training_steps=0,admission=False)
    theta.dump(out/'report.json',report)
    print('Pinned producer',REVISION,'weight bytes',report['weight_bytes'])


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    discover(a.output)


if __name__=='__main__':main()
