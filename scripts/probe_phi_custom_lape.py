"""dev364: candidate LAPE for exact dev343 schema, gated on dev363 cold and fresh reference reproduction."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_local_lape_source as producer
import probe_theta_local_lape_qualification as q
import probe_qwen8b_streamed_lape as stream
from probe_theta_reference_roundtrip import vector_digest,state_digest

CONTRACT='dev364-phi-custom-lape-v1'
REPORT_PIN='6a24a72a3af9146cb06ac8e74bcf28baada0ad125c9b36adc79b73f689f585b7'
VECTOR_PIN='7db2fcbb319a3909a7f08616f5257734d6cfb44fd1a237f9b9fbc3ccb5aa3e0c'
SOURCE_PIN='f533fe993f67829862c5375c7e3d3027d0a28025adfb6bbd461973651194b4dd'
SCHEMA={'instruction':(64,), 'key.weight':(64,3072), 'mix.bias':(64,),
    'mix.weight':(64,128), 'output.weight':(3072,64), 'query.weight':(64,3072),
    'value.weight':(64,3072)}
require=discovery.require


def adapter_contract(prior,index):
    schemas={n:discovery.adapter_schema(prior/n) for n in discovery.PRIOR_PINS}
    require(all(v==SCHEMA for v in schemas.values()),'exact four dev343 schemas')
    cov=discovery.coverage(SCHEMA,index)
    require(cov['total']==7 and cov['covered']==0,'seven absent exact bundled keys')
    return cov


def screen_vectors(material,report):
    import torch
    require(set(material)=={'raw','normalized','reference'}
        and material['raw'].shape==(7,4096)
        and material['normalized'].shape==material['reference'].shape==(7,512)
        and all(x.dtype==torch.float32 and bool(torch.isfinite(x).all()) for x in material.values()),'reference material ABI')
    require(state_digest(material)==report['material_state_sha256'],'reference state digest')
    normalized=torch.stack([q.normalized_prefix(v) for v in material['raw']])
    require(torch.equal(normalized,material['normalized']),'exact normalization')
    require(len(report['records'])==7 and all(row['key']==key and row['raw_sha256']==vector_digest(v)
        for key,row,v in zip(producer.REFERENCES,report['records'],material['raw'])),'reference raw receipts')
    matrix=normalized.double()@material['reference'].double().T
    require(torch.allclose(matrix,torch.tensor(report['similarity'],dtype=torch.float64),rtol=0,atol=1e-12),'recomputed reference matrix')
    screen=producer.evaluate_similarity(matrix.tolist())
    require(screen['passed'] and report['screen']['passed'],'all seven reference gates')
    return screen


def dependency(path):
    from safetensors.torch import load_file
    require(set(p.name for p in path.iterdir())=={'report.json','cold.json','reference-vectors.safetensors'},'final dev363 evidence only')
    require(discovery.sha(path/'report.json')==REPORT_PIN and discovery.sha(path/'reference-vectors.safetensors')==VECTOR_PIN,'independently audited pre-cold pins')
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(r['contract']==stream.CONTRACT and r['status']=='COMPLETED'
        and r['source_revision']==producer.REVISION and r['source_state_sha256']==SOURCE_PIN
        and r['source_unchanged'] and r['training_steps']==0 and not r['admission']
        and r['material_file_sha256']==VECTOR_PIN and len(r['source_tensor_sha256'])==398
        and stream.aggregate(r['source_tensor_sha256'])==SOURCE_PIN
        and c['cold_exact'] and c['screen_passed'] and c['training_steps']==0
        and c['report_sha256']==REPORT_PIN and c['actual']==r,'exact successful dev363 cold prerequisite')
    m=load_file(str(path/'reference-vectors.safetensors'))
    screen_vectors(m,r)
    return r,m,discovery.sha(path/'cold.json')


def execute(paths,prior,reference,out,cold):
    import torch
    import transformers
    from transformers import AutoTokenizer
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    require(transformers.__version__=='4.57.1','pinned native version')
    r,old,cold_hash=dependency(reference)
    require(paths['pins_sha256']==discovery.sha(q.PINS_PATH)==r['pins_sha256'],'prepared exact pins')
    p=q.pins();root=Path(paths['producer']);bundle=Path(paths['theta'])
    q.check_snapshot(root,p['revision'],p['files']);q.check_snapshot(bundle,p['theta']['revision'],p['theta']['files'])
    torch.set_num_threads(2);torch.manual_seed(363);torch.use_deterministic_algorithms(True)
    lape=discovery.read(bundle/'preprocessing/lape_config.json')
    discovery.bundled_lape_contract(lape,p['theta']['revision'],discovery.sha(bundle/'preprocessing/lape_config.json'),
        discovery.sha(bundle/'preprocessing/lape_index.json'))
    cov=adapter_contract(prior,discovery.index_rows(discovery.read(bundle/'preprocessing/lape_index.json')))
    refs,positions,ref_hashes=q.reference_vectors(bundle)
    require(torch.equal(refs,old['reference']) and positions==r['reference_rows']
        and ref_hashes==r['reference_raw_sha256'],'authentic reference bundle')
    tok=AutoTokenizer.from_pretrained(root,trust_remote_code=False,local_files_only=True,padding_side='left')
    model,runner=stream.build(root)
    def forward(key):
        text=lape['layer_prompt']+key
        batch=tok(text,add_special_tokens=True,truncation=False,return_tensors='pt')
        ids=q.token_contract(batch)
        runner.begin();o=model(**batch,use_cache=False,return_dict=True)
        require(runner.end()==SOURCE_PIN and runner.hashes==r['source_tensor_sha256'],'exact qualified source tensor hashes')
        raw=q.last_pool(o.last_hidden_state,batch['attention_mask'])[0].float().cpu().contiguous().clone()
        require(raw.shape==(4096,) and bool(torch.isfinite(raw).all()),'native vector ABI')
        return raw,dict(key=key,prompt=text,input_ids=ids,raw_sha256=vector_digest(raw),groups=len(runner.visits))
    with runner,torch.inference_mode():
        vectors=[];receipts=[]
        for key in producer.REFERENCES:
            v,receipt=forward(key);vectors.append(v);receipts.append(receipt)
        raw=torch.stack(vectors);norm=torch.stack([q.normalized_prefix(v) for v in raw])
        matrix=(norm.double()@refs.double().T).tolist()
        screen=producer.evaluate_similarity(matrix)
        # Separate historical exactness from an explicit bounded cross-run comparison.
        similarity=(norm.double()*old['normalized'].double()).sum(dim=1).tolist()
        anchor=dict(contract=CONTRACT,reference_report_sha256=REPORT_PIN,reference_cold_sha256=cold_hash,
            source_state_sha256=SOURCE_PIN,reference_records=receipts,screen=screen,similarity=matrix,
            historical_raw_exact=torch.equal(raw,old['raw']),historical_prefix_cosine=similarity,
            historical_prefix_gate=all(v>=.999 for v in similarity))
        if cold:require(discovery.read(out/'reference-screen.json')==anchor,'exact cold anchor')
        else:discovery.dump(out/'reference-screen.json',anchor)
        require(screen['passed'] and anchor['historical_prefix_gate'],'fresh reference reproduction before custom generation')
        custom_raw={};custom_lape={};records=[]
        for row in cov['rows']:
            v,receipt=forward(row['lape'])
            key=row['key'];custom_raw[key]=v;custom_lape[key]=q.normalized_prefix(v).contiguous()
            records.append(dict(**receipt,tensor_key=key,shape=row['shape'],lape_sha256=vector_digest(custom_lape[key])))
            print('custom tensor',key,flush=True)
    require(set(custom_lape)==set(SCHEMA) and len({vector_digest(v) for v in custom_lape.values()})==7,'distinct custom vectors')
    q.check_snapshot(root,p['revision'],p['files'])
    material=dict(raw=raw,normalized=norm,reference=refs)
    report=dict(contract=CONTRACT,status='COMPLETED',source_revision=p['revision'],source_state_sha256=SOURCE_PIN,
        source_tensor_sha256=runner.hashes,source_unchanged=True,reference_report_sha256=REPORT_PIN,
        reference_cold_sha256=cold_hash,reference_screen_sha256=discovery.sha(out/'reference-screen.json'),
        schema={k:list(v) for k,v in SCHEMA.items()},adapter_material_sha256=discovery.PRIOR_PINS,
        exact_bundled_coverage=0,generated_candidates=7,records=records,reference_state_sha256=state_digest(material),
        raw_state_sha256=state_digest(custom_raw),lape_state_sha256=state_digest(custom_lape),
        max_resident_parameter_group_bytes=runner.max_group_bytes,torch=torch.__version__,transformers=transformers.__version__,
        custom_lape_generated=True,custom_lape_behavior_qualified=False,provider_equivalence_qualified=False,
        full_resident_parity_qualified=False,training_steps=0,admission=False)
    return report,{'reference-vectors.safetensors':material,'custom-raw.safetensors':custom_raw,'custom-lape.safetensors':custom_lape}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('paths','prior','reference','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    from safetensors.torch import save_file,load_file
    paths=discovery.read(a.paths);cold=a.phase=='cold'
    if not cold:a.output.mkdir(parents=True,exist_ok=False)
    report,material=execute(paths,a.prior,a.reference,a.output,cold)
    for name,m in material.items():
        path=a.output/name
        if cold:require(state_digest(load_file(str(path)))==state_digest(m),'exact saved vector material')
        else:save_file(m,str(path))
    report['material_sha256']={k:discovery.sha(a.output/k) for k in material}
    if not cold:discovery.dump(a.output/'report.json',report)
    else:
        exact=discovery.read(a.output/'report.json')==report
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=discovery.sha(a.output/'report.json'),actual=report))
        require(exact,'exact custom LAPE cold')


if __name__=='__main__':main()
