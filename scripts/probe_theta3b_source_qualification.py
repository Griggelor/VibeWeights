"""dev355: qualify larger Theta source metadata, never execute a mutable revision."""
import argparse
import re
from pathlib import Path
import probe_theta_source_compatibility as small
import probe_theta_trained_reference_retention as trained

REPO='weightspacelabs/theta-3B'
CONTRACT='dev355-theta3b-source-qualification-v1'
CAP=20*1024**3
require=small.require


def inventory(info):
    require(info.id==REPO and re.fullmatch('[0-9a-f]{40}',info.sha or ''),'3B source identity')
    require(info.card_data is not None and getattr(info.card_data,'license',None)=='mit','MIT license')
    out={}
    for s in info.siblings:
        n=s.rfilename
        if not small.allowed(n):continue
        require(n not in out and type(s.size) is int and 0<s.size<=CAP,'size or duplicate')
        if s.lfs:
            require(re.fullmatch('[0-9a-f]{64}',s.lfs.sha256 or '') and s.lfs.size==s.size,'LFS metadata')
            digest={'sha256':s.lfs.sha256}
        else:
            require(re.fullmatch('[0-9a-f]{40}',s.blob_id or ''),'git blob metadata')
            digest={'git_blob_sha1':s.blob_id}
        out[n]=dict(bytes=s.size,**digest)
    require(small.MANDATORY<=set(out),'required file set')
    weights={n for n in out if n.startswith('model/') and n.endswith('.safetensors')}
    require(bool(weights) and all('sha256' in out[n] for n in weights|{'preprocessing/lape.safetensors'}),'safe weight hashes')
    require(sum(v['bytes'] for v in out.values())<=CAP,'snapshot size budget')
    require(all(v['bytes']<=small.INDEX_CAP for n,v in out.items() if n in small.SMALL),'metadata bound')
    return out


def bundle_identity(files,metadata):
    # Compare exact bytes, not just keys or same model family.
    return dict(config_same=metadata['preprocessing/lape_config.json']==small.PINNED_LAPE_CONFIG,
        index_same=metadata['preprocessing/lape_index.json']==small.PINNED_INDEX,
        matrix_same=files['preprocessing/lape.safetensors'].get('sha256')==
            'cec11468762c75ee42fb50ecc1a275e3705b546671613ec472113d44dc173178')


def discover(prior,out):
    from huggingface_hub import HfApi,hf_hub_download
    schemas={n:small.adapter_schema(prior/n) for n in small.PRIOR_PINS}
    require(all(s==next(iter(schemas.values())) for s in schemas.values()),'adapter schema')
    api=HfApi()
    initial=api.model_info(REPO,files_metadata=True)
    require(re.fullmatch('[0-9a-f]{40}',initial.sha or ''),'immutable revision')
    info=api.model_info(REPO,revision=initial.sha,files_metadata=True)
    require(info.sha==initial.sha,'exact pinned revision')
    files=inventory(info)
    out.mkdir(parents=True,exist_ok=False)
    metadata={}
    for n in sorted(small.SMALL&set(files)):
        path=Path(hf_hub_download(REPO,n,revision=info.sha))
        metadata[n]=small.verify_file(path,files[n])
        dest=out/'metadata'/n;dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(path.read_bytes())
    bundle=bundle_identity(files,metadata)
    index=small.index_rows(small.read(out/'metadata/preprocessing/lape_index.json'))
    cfg=small.read(out/'metadata/model/config.json')
    lape=small.read(out/'metadata/preprocessing/lape_config.json')
    weights={n for n in files if n.startswith('model/') and n.endswith('.safetensors')}
    if 'model/model.safetensors.index.json' in metadata:
        require(set('model/'+v for v in small.read(out/'metadata/model/model.safetensors.index.json')['weight_map'].values())==weights,'exact shard map')
    else:require(weights=={'model/model.safetensors'},'single checkpoint file')
    report=dict(contract=CONTRACT,status='COMPLETED',repo=REPO,revision=info.sha,
        code_revision=small.CODE,license='mit',files=files,metadata_sha256=metadata,
        model_config=cfg,lape_config=lape,lape_index_rows=len(index),bundle_identity=bundle,
        weight_bytes=sum(files[n]['bytes'] for n in weights),
        reference_coverage=small.coverage(small.REFERENCE,index),trained_cnn_coverage=small.coverage(trained.SCHEMA,index),
        adapter_coverage=small.coverage(next(iter(schemas.values())),index),
        downloaded_model_weights=False,model_executed=False,training_steps=0,admission=False)
    small.dump(out/'report.json',report)
    require(type(cfg.get('d_model')) is int and cfg['d_model']%128==0 and type(cfg.get('num_layers')) is int and cfg['num_layers']>0,'architecture ABI')
    require(all(bundle.values()),'3B bundle differs; separate LAPE source qualification required')
    require(report['reference_coverage']['complete'] and report['trained_cnn_coverage']['complete'],'reference LAPE coverage')
    print(info.sha,report['weight_bytes'],cfg,bundle)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--prior',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();discover(a.prior,a.output)


if __name__=='__main__':main()
