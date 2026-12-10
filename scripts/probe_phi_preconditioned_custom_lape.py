"""dev369: actual custom Phi LAPE candidates with independently qualified dev365 transport."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_local_lape_source as producer
import probe_theta_local_lape_qualification as q
import probe_qwen8b_streamed_lape as stream
import probe_qwen8b_preconditioned_reference as qualified
from probe_phi_custom_lape import adapter_contract,screen_vectors,SCHEMA
from probe_phi_theta_multiwindow_abi import read_prior,ORDER
from probe_theta_reference_roundtrip import vector_digest,state_digest

CONTRACT='dev369-phi-preconditioned-custom-lape-v1'
REPORT_PIN='3460e1210c48fe4a312c0041941febd669492fc4cdd700a65fb92a12fd8952a4'
COLD_PIN='28192901cfb2e824124e2c521354e0438c2b5a8de270a6adfb727f76be473d15'
VECTOR_PIN='1170d15456b9c91ee418586a8ac75ecf753788e8743e8f34468c57109ae2061d'
WARM_PIN='11e4498630b53326e1f0b8eaa98ef58fd0988efff66fab4a5eeb01a7bbd5fa7c'
WARM_RECEIPT='a1b6d9bd60e3743921f8436e3f9398e8dad0bd44ee623b1f323d97a5d02728ae'
SOURCE_PIN=qualified.SOURCE
PINS={'report.json':REPORT_PIN,'cold.json':COLD_PIN,'reference-vectors.safetensors':VECTOR_PIN,
      'cold-reference-vectors.safetensors':VECTOR_PIN,'warmup-vectors.safetensors':WARM_PIN,
      'cold-warmup-vectors.safetensors':WARM_PIN,'warmup.json':WARM_RECEIPT,'cold-warmup.json':WARM_RECEIPT}
require=discovery.require

def dependency(path):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in path.iterdir())==set(PINS),'exact final dev365 files only')
    for n,h in PINS.items():require(discovery.sha(path/n)==h,'independent dev365 member pin '+n)
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(r['contract']==qualified.CONTRACT and r['status']=='COMPLETED'
        and r['source_revision']==producer.REVISION and r['source_state_sha256']==SOURCE_PIN
        and r['source_unchanged'] and r['training_steps']==0 and not r['admission']
        and not r['prior_cold_failure_waived'] and r['priming_count']==qualified.PRIMING_COUNT==2
        and r['priming_key']==producer.REFERENCES[0] and not r['priming_used_as_scored_output']
        and r['material_file_sha256']==VECTOR_PIN and len(r['source_tensor_sha256'])==398
        and stream.aggregate(r['source_tensor_sha256'])==SOURCE_PIN
        and c['cold_exact'] and c['screen_passed'] and c['training_steps']==0
        and c['report_sha256']==REPORT_PIN and c['actual']==r
        and c['cold_material_file_sha256']==VECTOR_PIN
        and c['raw_equal_by_reference']==[True]*7,'exact successful dev365 cold prerequisite')
    m=load_file(str(path/'reference-vectors.safetensors'))
    cold=load_file(str(path/'cold-reference-vectors.safetensors'))
    require(set(cold)==set(m) and all(torch.equal(v,cold[k]) for k,v in m.items()),'exact cold reference tensors')
    screen_vectors(m,r)
    w=discovery.read(path/'warmup.json')
    warm=load_file(str(path/'warmup-vectors.safetensors'))
    require(set(warm)=={'raw'} and warm['raw'].shape==(2,4096)
        and w['material_sha256']==WARM_PIN and w['warmup_state_sha256']==state_digest(warm)
        and all(torch.equal(v,m['raw'][0]) for v in warm['raw'])
        and w['same_as_first_scored']==[True,True] and w['same_priming_pair'],'audited warmup evidence')
    return r,m

def execute(paths,prior,reference,out,cold):
    import torch
    import transformers
    from transformers import AutoTokenizer
    from safetensors.torch import save_file
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    require(transformers.__version__=='4.57.1','pinned native version')
    r,old=dependency(reference)
    require(paths['pins_sha256']==discovery.sha(q.PINS_PATH)==r['pins_sha256'],'exact prepared source pins')
    p=q.pins();root=Path(paths['producer']);bundle=Path(paths['theta'])
    q.check_snapshot(root,p['revision'],p['files']);q.check_snapshot(bundle,p['theta']['revision'],p['theta']['files'])
    torch.set_num_threads(2);torch.manual_seed(363);torch.use_deterministic_algorithms(True)
    lape=discovery.read(bundle/'preprocessing/lape_config.json')
    discovery.bundled_lape_contract(lape,p['theta']['revision'],discovery.sha(bundle/'preprocessing/lape_config.json'),
        discovery.sha(bundle/'preprocessing/lape_index.json'))
    # Load exact original state hashes to bind the schema, not to construct the embedding text.
    read_prior(prior)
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
        print('native forward',key,flush=True)
        return raw,dict(key=key,prompt=text,input_ids=ids,raw_sha256=vector_digest(raw),groups=len(runner.visits))
    prefix='cold-' if cold else ''
    with runner,torch.inference_mode():
        warm,scored=qualified.fixed_sequence(forward)
        raw=torch.stack([x[0] for x in scored]);warm_raw=torch.stack([x[0] for x in warm])
        norm=torch.stack([q.normalized_prefix(v) for v in raw])
        matrix=(norm.double()@refs.double().T).tolist()
        screen=producer.evaluate_similarity(matrix)
        similarity=(norm.double()*old['normalized'].double()).sum(dim=1).tolist()
        anchor=dict(contract=CONTRACT,reference_report_sha256=REPORT_PIN,reference_cold_sha256=COLD_PIN,
            source_state_sha256=SOURCE_PIN,reference_records=[x[1] for x in scored],
            screen=screen,similarity=matrix,historical_raw_exact=torch.equal(raw,old['raw']),
            historical_prefix_cosine=similarity,historical_prefix_gate=all(v>=.999 for v in similarity),
            priming_count=2,priming_key=producer.REFERENCES[0],priming_used_as_scored_output=False)
        material={'raw':raw,'normalized':norm,'reference':refs}
        warm_material={'raw':warm_raw}
        warm_receipt=dict(records=[x[1] for x in warm],same_as_first_scored=[torch.equal(v,raw[0]) for v in warm_raw],
            max_abs_difference_to_first_scored=[float((v-raw[0]).abs().max()) for v in warm_raw],
            warmup_state_sha256=state_digest(warm_material))
        # Persist diagnostic raw bytes before applying the gate, including on failure.
        for n,m in (('reference-vectors.safetensors',material),('warmup-vectors.safetensors',warm_material)):
            save_file(m,str(out/(prefix+n)))
        discovery.dump(out/(prefix+'reference-screen.json'),anchor)
        discovery.dump(out/(prefix+'warmup.json'),warm_receipt)
        if cold:
            require(discovery.read(out/'reference-screen.json')==anchor
                and discovery.sha(out/'reference-vectors.safetensors')==discovery.sha(out/'cold-reference-vectors.safetensors'),
                'exact cold measured reference anchor before custom generation')
        require(screen['passed'] and anchor['historical_prefix_gate'],'fresh reference screen before custom generation')
        custom_raw={};custom_lape={};records=[]
        # Preserve native canonical layer identity in records, not safetensors sort order.
        rows={v['key']:v for v in cov['rows']}
        for key in ORDER:
            row=rows[key];v,receipt=forward(row['lape'])
            custom_raw[key]=v;custom_lape[key]=q.normalized_prefix(v).contiguous()
            records.append(dict(**receipt,tensor_key=key,shape=row['shape'],lape_sha256=vector_digest(custom_lape[key])))
    require(set(custom_lape)==set(SCHEMA) and len({vector_digest(v) for v in custom_lape.values()})==7,'seven distinct custom vectors')
    q.check_snapshot(root,p['revision'],p['files'])
    for n,m in (('custom-raw.safetensors',custom_raw),('custom-lape.safetensors',custom_lape)):
        save_file(m,str(out/(prefix+n)))
    names=('reference-vectors.safetensors','reference-screen.json','custom-raw.safetensors','custom-lape.safetensors')
    return dict(contract=CONTRACT,status='COMPLETED',source_revision=p['revision'],source_state_sha256=SOURCE_PIN,
        source_tensor_sha256=runner.hashes,source_unchanged=True,reference_report_sha256=REPORT_PIN,
        reference_cold_sha256=COLD_PIN,native_order=list(ORDER),schema={k:list(v) for k,v in SCHEMA.items()},
        adapter_material_sha256=discovery.PRIOR_PINS,exact_bundled_coverage=0,generated_candidates=7,
        records=records,reference_state_sha256=state_digest(material),raw_state_sha256=state_digest(custom_raw),
        lape_state_sha256=state_digest(custom_lape),material_sha256={k:discovery.sha(out/(prefix+k)) for k in names},
        max_resident_parameter_group_bytes=runner.max_group_bytes,torch=torch.__version__,transformers=transformers.__version__,
        custom_lape_generated=True,custom_lape_behavior_qualified=False,provider_equivalence_qualified=False,
        full_resident_parity_qualified=False,priming_count=2,training_steps=0,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('paths','prior','reference','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    cold=a.phase=='cold'
    if not cold:a.output.mkdir(parents=True,exist_ok=False)
    try:
        report=execute(discovery.read(a.paths),a.prior,a.reference,a.output,cold)
    except Exception as e:
        if cold:discovery.dump(a.output/'cold.json',dict(cold_exact=False,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),error=type(e).__name__+': '+str(e),admission=False))
        raise
    if not cold:discovery.dump(a.output/'report.json',report)
    else:
        saved=discovery.read(a.output/'report.json')
        exact=saved==report and all(discovery.sha(a.output/n)==h for n,h in saved['material_sha256'].items())
        warm_exact=all(discovery.sha(a.output/n)==discovery.sha(a.output/('cold-'+n)) for n in ('warmup.json','warmup-vectors.safetensors'))
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=report,warmup_exact=warm_exact,admission=False))
        require(exact,'exact measured reference and custom candidate cold')

if __name__=='__main__':main()
