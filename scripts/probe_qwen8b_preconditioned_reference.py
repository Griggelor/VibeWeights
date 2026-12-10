"""dev365: fixed startup preconditioning as a distinct native Qwen reference transport."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_local_lape_source as producer
import probe_theta_local_lape_qualification as q
import probe_qwen8b_streamed_lape as stream
from probe_theta_reference_roundtrip import vector_digest,state_digest

CONTRACT='dev365-qwen8b-fixed-preconditioned-reference-v1'
SOURCE='f533fe993f67829862c5375c7e3d3027d0a28025adfb6bbd461973651194b4dd'
HISTORICAL_REPORT='6a24a72a3af9146cb06ac8e74bcf28baada0ad125c9b36adc79b73f689f585b7'
HISTORICAL_COLD='77341f403cd8be93910d46dfe6c88ad256a98af7bb3de6310011424a31eeed43'
HISTORICAL_VECTORS='7db2fcbb319a3909a7f08616f5257734d6cfb44fd1a237f9b9fbc3ccb5aa3e0c'
PRIMING_COUNT=2
require=discovery.require


def historical(path):
    require(set(p.name for p in path.iterdir())=={'report.json','cold.json','reference-vectors.safetensors'},'exact historical files')
    for n,h in (('report.json',HISTORICAL_REPORT),('cold.json',HISTORICAL_COLD),('reference-vectors.safetensors',HISTORICAL_VECTORS)):
        require(discovery.sha(path/n)==h,'exact historical failure '+n)
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(r['contract']==stream.CONTRACT and r['screen']['passed'] and c['actual']['screen']['passed']
        and c['cold_exact'] is False and c['report_sha256']==HISTORICAL_REPORT
        and r['source_state_sha256']==c['actual']['source_state_sha256']==SOURCE
        and r['source_tensor_sha256']==c['actual']['source_tensor_sha256']
        and stream.aggregate(r['source_tensor_sha256'])==SOURCE,'preserved exact historical failure')
    return r


def fixed_sequence(forward):
    """Fixed two priming calls, never adapt to their values or select best of repeats."""
    warm=[forward(producer.REFERENCES[0]) for _ in range(PRIMING_COUNT)]
    scored=[forward(key) for key in producer.REFERENCES]
    return warm,scored


def execute(paths,prior):
    import torch
    import transformers
    from transformers import AutoTokenizer
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    require(transformers.__version__=='4.57.1','pinned native version')
    old=historical(prior)
    require(paths['pins_sha256']==discovery.sha(q.PINS_PATH)==old['pins_sha256'],'exact source pins')
    p=q.pins();root=Path(paths['producer']);bundle=Path(paths['theta'])
    q.check_snapshot(root,p['revision'],p['files']);q.check_snapshot(bundle,p['theta']['revision'],p['theta']['files'])
    torch.set_num_threads(2);torch.manual_seed(363);torch.use_deterministic_algorithms(True)
    lape=discovery.read(bundle/'preprocessing/lape_config.json')
    discovery.bundled_lape_contract(lape,p['theta']['revision'],discovery.sha(bundle/'preprocessing/lape_config.json'),
        discovery.sha(bundle/'preprocessing/lape_index.json'))
    refs,positions,ref_hashes=q.reference_vectors(bundle)
    require(positions==old['reference_rows'] and ref_hashes==old['reference_raw_sha256'],'exact bundled references')
    tok=AutoTokenizer.from_pretrained(root,trust_remote_code=False,local_files_only=True,padding_side='left')
    model,runner=stream.build(root)
    def forward(key):
        text=lape['layer_prompt']+key
        batch=tok(text,add_special_tokens=True,truncation=False,return_tensors='pt')
        ids=q.token_contract(batch)
        runner.begin();o=model(**batch,use_cache=False,return_dict=True)
        require(runner.end()==SOURCE and runner.hashes==old['source_tensor_sha256'],'original source hash')
        raw=q.last_pool(o.last_hidden_state,batch['attention_mask'])[0].float().cpu().contiguous().clone()
        require(raw.shape==(4096,) and bool(torch.isfinite(raw).all()),'native vector ABI')
        print('native forward',key,flush=True)
        return raw,dict(key=key,prompt=text,input_ids=ids,raw_sha256=vector_digest(raw),groups=len(runner.visits))
    with runner,torch.inference_mode():
        warm,scored=fixed_sequence(forward)
    warm_raw=torch.stack([x[0] for x in warm]);raw=torch.stack([x[0] for x in scored])
    norm=torch.stack([q.normalized_prefix(v) for v in raw])
    matrix=(norm.double()@refs.double().T).tolist()
    screen=producer.evaluate_similarity(matrix)
    material={'raw':raw,'normalized':norm,'reference':refs}
    warm_material={'raw':warm_raw}
    warm_receipt=dict(records=[x[1] for x in warm],first_scored_raw_sha256=vector_digest(raw[0]),
        same_as_first_scored=[torch.equal(v,raw[0]) for v in warm_raw],
        same_priming_pair=torch.equal(warm_raw[0],warm_raw[1]),
        max_abs_difference_to_first_scored=[float((v-raw[0]).abs().max()) for v in warm_raw],
        warmup_state_sha256=state_digest(warm_material))
    q.check_snapshot(root,p['revision'],p['files'])
    report=dict(contract=CONTRACT,status='COMPLETED',source_revision=p['revision'],source_state_sha256=SOURCE,
        source_tensor_sha256=runner.hashes,source_unchanged=True,pins_sha256=old['pins_sha256'],
        historical_failed_report_sha256=HISTORICAL_REPORT,historical_failed_cold_sha256=HISTORICAL_COLD,
        prior_cold_failure_waived=False,execution='native-layerwise-residency-fixed-preconditioning',
        priming_count=PRIMING_COUNT,priming_key=producer.REFERENCES[0],priming_used_as_scored_output=False,
        reference_rows=positions,reference_raw_sha256=ref_hashes,records=[x[1] for x in scored],
        similarity=matrix,screen=screen,material_state_sha256=state_digest(material),
        max_resident_parameter_group_bytes=runner.max_group_bytes,parameters=sum(v.numel() for v in model.parameters()),
        torch=torch.__version__,transformers=transformers.__version__,device='cpu',precision='bf16',
        torch_threads=torch.get_num_threads(),torch_interop_threads=torch.get_num_interop_threads(),
        mkldnn_enabled=torch.backends.mkldnn.enabled,torch_cpu_capability=torch.backends.cpu.get_cpu_capability(),
        training_steps=0,admission=False,custom_lape_qualified=False,provider_equivalence_qualified=False,
        full_resident_parity_qualified=False)
    return report,material,warm_receipt,warm_material


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('paths','prior','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    from safetensors.torch import save_file,load_file
    import torch
    cold=a.phase=='cold'
    if not cold:a.output.mkdir(parents=True,exist_ok=False)
    r,m,w,wm=execute(discovery.read(a.paths),a.prior)
    if not cold:
        save_file(m,str(a.output/'reference-vectors.safetensors'))
        save_file(wm,str(a.output/'warmup-vectors.safetensors'))
        w['material_sha256']=discovery.sha(a.output/'warmup-vectors.safetensors')
        discovery.dump(a.output/'warmup.json',w)
        r['material_file_sha256']=discovery.sha(a.output/'reference-vectors.safetensors')
        discovery.dump(a.output/'report.json',r)
        require(r['screen']['passed'],'measured reference screen FAIL')
    else:
        saved=discovery.read(a.output/'report.json')
        require(saved['contract']==CONTRACT and saved['material_file_sha256']==discovery.sha(a.output/'reference-vectors.safetensors'),'saved material pin')
        old=load_file(str(a.output/'reference-vectors.safetensors'))
        r['material_file_sha256']=saved['material_file_sha256']
        exact=r==saved and state_digest(old)==state_digest(m)
        save_file(m,str(a.output/'cold-reference-vectors.safetensors'))
        save_file(wm,str(a.output/'cold-warmup-vectors.safetensors'))
        w['material_sha256']=discovery.sha(a.output/'cold-warmup-vectors.safetensors')
        discovery.dump(a.output/'cold-warmup.json',w)
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=discovery.sha(a.output/'report.json'),
            actual=r,screen_passed=r['screen']['passed'],cold_material_file_sha256=discovery.sha(a.output/'cold-reference-vectors.safetensors'),
            raw_equal_by_reference=[torch.equal(x,y) for x,y in zip(old['raw'],m['raw'])],
            max_abs_raw_difference_by_reference=[float((x-y).abs().max()) for x,y in zip(old['raw'],m['raw'])],
            diagnostic_warmup_files=['warmup.json','warmup-vectors.safetensors','cold-warmup.json','cold-warmup-vectors.safetensors'],
            historical_failure_waived=False,custom_lape_qualified=False,admission=False))
        require(exact and r['screen']['passed'],'fixed preconditioned scored reference cold FAIL')


if __name__=='__main__':main()
