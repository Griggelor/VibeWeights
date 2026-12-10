"""dev362: restore compact Theta latents from schema only, then execute without Theta."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_size_reconstruction as size
import probe_theta3b_compact_latent_refinement as compact
import probe_theta3b_fresh_retention as fresh

CONTRACT='dev362-theta3b-source-free-restoration-v1'
PINS={'initial-latent.safetensors':'2bb96680a7a818b65e49e14d0d9c632efec5cacc8b983a5197c56577d285929c',
'initial.safetensors':'040d1db2c51072b3326195fd34cfd0bd786179da0672215905a206d028d4815c',
'preheld.json':'7333a624800130cf3e4d8aaaf455d43f43f153694ed2e53283171c1b221c8b45',
'refined-latent.safetensors':'a5619fead6eab3f5b6fb799e8c558ac04915185616d1f2c2d51e0374077cd253',
'refined.safetensors':'94093e69a6f1d63649f7e3a27fbfa89af2ce82977b3118a0a5c876bd02c18251',
'report.json':'722cd32078614dca9fcce6259d8ad8f3b1ba8644e36b5849ccc05af6b8033c50',
'cold.json':'69c8a0d90545847c9bf4f82a61b190091f2bce616d899d2763791b93e1410e49'}
ARMS=('initial','refined','zero_latent')
require=ref.require


def hash_json(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def schema():
    return [{'name':k,'shape':list(v),'dtype':'float32'} for k,v in trained.SCHEMA.items()]


def template(value):
    import torch
    require(value in (0.,.375),'fixed schema-only template')
    return {k:torch.full(v,value,dtype=torch.float32) for k,v in trained.SCHEMA.items()}


def deterministic():
    import torch
    torch.set_num_threads(2);torch.manual_seed(362);torch.use_deterministic_algorithms(True)
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')


def pack(prior,out):
    import torch
    from safetensors.torch import load_file,save_file
    require(set(p.name for p in prior.iterdir())==set(PINS),'exact dev361 files')
    for n,h in PINS.items():require(discovery.sha(prior/n)==h,'dev361 pin '+n)
    r=discovery.read(prior/'report.json');c=discovery.read(prior/'cold.json')
    require(r['contract']==compact.CONTRACT and r['status']=='COMPLETED' and all(r['gates'].values())
        and not r['admission'] and r['compact_window_rows']==126 and c['cold_exact']
        and c['report_sha256']==PINS['report.json'] and all(r[k]==v for k,v in c['actual'].items()),'exact prior compact result')
    zs={}
    for k in ('initial','refined'):
        z=load_file(str(prior/(k+'-latent.safetensors')))['z']
        require(z.shape==(126,128) and z.dtype==torch.float32 and bool(torch.isfinite(z).all())
            and ref.vector_digest(z)==r[k+'_latent_sha256'],'exact latent')
        zs[k]=z.contiguous().clone()
    require(not torch.equal(zs['initial'],zs['refined']),'distinct latents')
    out.mkdir(parents=True,exist_ok=False)
    save_file(zs,str(out/'latents.safetensors'))
    expectations={}
    for split,row in r['results'].items():
        expectations[split]=dict(input_sha256=row['input_sha256'],target_sha256=row['target_sha256'],
            arms={k:dict(correct=row['arms']['compact_'+k]['correct'],
                prediction_sha256=hash_json(row['arms']['compact_'+k]['predicted']),
                output_sha256=row['arms']['compact_'+k]['output_sha256']) for k in ('initial','refined')})
    discovery.dump(out/'manifest.json',dict(contract=CONTRACT,schema=schema(),source_report_sha256=PINS['report.json'],
        theta_revision=r['revision'],theta_state_sha256=r['theta_state_sha256'],lape=r['lape'],
        compact_rows=126,latent_file_sha256=discovery.sha(out/'latents.safetensors'),
        latent_hashes={k:r[k+'_latent_sha256'] for k in zs},
        expected_material_hashes={k:r[k+'_state_sha256'] for k in zs},expectations=expectations,
        original_weights_in_bundle=False,decoded_weights_in_bundle=False,training_steps=0,admission=False))


def bundle(path):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in path.iterdir())=={'latents.safetensors','manifest.json'},'latent-only transport file set')
    m=discovery.read(path/'manifest.json')
    require(m['contract']==CONTRACT and m['schema']==schema() and m['source_report_sha256']==PINS['report.json']
        and m['theta_revision']==size.specification('3B')['revision'] and m['compact_rows']==126
        and not m['original_weights_in_bundle'] and not m['decoded_weights_in_bundle']
        and m['training_steps']==0 and not m['admission']
        and m['latent_file_sha256']==discovery.sha(path/'latents.safetensors'),'transport manifest')
    z=load_file(str(path/'latents.safetensors'))
    require(set(z)=={'initial','refined'} and all(t.shape==(126,128) and t.dtype==torch.float32
        and bool(torch.isfinite(t).all()) and ref.vector_digest(t)==m['latent_hashes'][k] for k,t in z.items()),'transport latent ABI')
    require(not torch.equal(z['initial'],z['refined']),'distinct transported material')
    return m,z


def restore(path,bundle_dir,out,cold):
    import torch
    from theta.windowing import Window,to_state_dict
    from safetensors.torch import load_file,save_file
    deterministic()
    m,z=bundle(bundle_dir)
    pipe=size.load(path,size.specification('3B'),'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    require(before==m['theta_state_sha256'],'exact frozen Theta')
    signals,lape=trained.authentic_vectors(path)
    require(lape==m['lape'],'authentic LAPE receipt')
    templates={k:template(v) for k,v in (('zero',0.),('sentinel',.375))}
    windows={k:compact.compact_window(pipe.prepare_state(t,signals)[0]) for k,t in templates.items()}
    a,b=windows['zero'],windows['sentinel']
    require(a.tokens.shape[0]==b.tokens.shape[0]==126 and not torch.equal(a.tokens,b.tokens)
        and torch.equal(a.mask,b.mask) and torch.equal(a.pos,b.pos)
        and set(a.signals)==set(b.signals) and all(torch.equal(v,b.signals[k]) for k,v in a.signals.items()),'schema-only conditioning invariance')
    z['zero_latent']=torch.zeros_like(z['refined'])
    hashes={};files={};history={}
    for k in ARMS:
        outputs={}
        for t,w in windows.items():
            with torch.no_grad():
                raw=pipe.model.decode(z[k].unsqueeze(0),w.pos.unsqueeze(0),
                    signals={n:v.unsqueeze(0) for n,v in w.signals.items()},batch_size=1)[0]
                outputs[t]=compact.material_state(to_state_dict([Window(raw,w.mask,w.pos)],templates[t],pipe.tokenizer))
            trained.load_material(outputs[t])
        h=ref.state_digest(outputs['zero'])
        require(h==ref.state_digest(outputs['sentinel']),'template-value independent exact restoration')
        name=k+'.safetensors'
        if cold:require(ref.state_digest(load_file(str(out/name)))==h,'cold material exact')
        else:save_file(outputs['zero'],str(out/name))
        files[name]=discovery.sha(out/name);hashes[k]=h
        if k!='zero_latent':history[k]=h==m['expected_material_hashes'][k]
    require(len(set(hashes.values()))==3,'distinct restored arms')
    require(ref.state_digest(pipe.model.state_dict())==before,'frozen Theta')
    return dict(contract=CONTRACT,status='COMPLETED',bundle_manifest_sha256=discovery.sha(bundle_dir/'manifest.json'),
        theta_state_sha256=before,material_hashes=hashes,files=files,template_value_independence=True,
        historical_state_exact=history,all_historical_state_exact=all(history.values()),
        original_weights_loaded=False,original_decoded_weights_loaded=False,training_steps=0,admission=False)


def readout(bundle_dir,restored,out,cold):
    from safetensors.torch import load_file
    deterministic()
    m,_=bundle(bundle_dir)
    r=discovery.read(restored/'report.json');c=discovery.read(restored/'cold.json')
    require(set(p.name for p in restored.iterdir())=={k+'.safetensors' for k in ARMS}|{'report.json','cold.json'},
        'restoration output file set')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and not r['admission']
        and r['bundle_manifest_sha256']==discovery.sha(bundle_dir/'manifest.json')
        and r['template_value_independence'] and not r['original_weights_loaded']
        and not r['original_decoded_weights_loaded'] and r['training_steps']==0
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==discovery.sha(restored/'report.json'),'exact cold restoration dependency')
    models={}
    for k in ARMS:
        n=k+'.safetensors'
        require(discovery.sha(restored/n)==r['files'][n],'restored file pin')
        s=load_file(str(restored/n))
        require(ref.state_digest(s)==r['material_hashes'][k],'restored state pin')
        models[k]=trained.load_material(s)
    results={};comparison={}
    for split in compact.COHORT:
        x,y=compact.data(split);e=m['expectations'][split]
        require(ref.vector_digest(x)==e['input_sha256'] and ref.vector_digest(y)==e['target_sha256'],'exact historical cohort')
        row={k:fresh.evaluate(model,x,y) for k,model in models.items()}
        results[split]=dict(input_sha256=e['input_sha256'],target_sha256=e['target_sha256'],labels=y.tolist(),arms=row)
        comparison[split]={k:dict(prediction_exact=hash_json(row[k]['predicted'])==e['arms'][k]['prediction_sha256'],
            logit_exact=row[k]['output_sha256']==e['arms'][k]['output_sha256'],
            count_exact=row[k]['correct']==e['arms'][k]['correct']) for k in ('initial','refined')}
    require(all(ref.state_digest(model.state_dict())==r['material_hashes'][k] for k,model in models.items()),'frozen deployed weights')
    report=dict(contract=CONTRACT,status='COMPLETED',restored_report_sha256=discovery.sha(restored/'report.json'),
        results=results,comparison=comparison,historical_state_exact=r['historical_state_exact'],
        historical_prediction_exact=all(a['prediction_exact'] for v in comparison.values() for a in v.values()),
        historical_logit_exact=all(a['logit_exact'] for v in comparison.values() for a in v.values()),
        refined_above_zero=all(v['arms']['refined']['accuracy']>v['arms']['zero_latent']['accuracy'] for v in results.values()),
        teacher_used_in_candidate_inference=False,theta_executed=False,original_weights_loaded=False,
        frozen_material=True,training_steps=0,admission=False,assimilation_pass=False)
    if cold:
        saved=discovery.read(out/'report.json');exact=saved==report
        discovery.dump(out/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=discovery.sha(out/'report.json'),actual=report))
        require(exact,'exact cold independent native readout')
    else:discovery.dump(out/'report.json',report)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('pack','restore','restore-cold','readout','readout-cold'))
    for k in ('prior','bundle','snapshot-file','restored','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    require(a.output is not None,'output')
    if a.phase=='pack':pack(a.prior,a.output);return
    if a.phase in ('restore','restore-cold'):
        snap=discovery.read(a.snapshot_file)
        require(snap['variant']=='3B' and snap['revision']==size.specification('3B')['revision'],'prepared exact 3B')
        cold=a.phase=='restore-cold'
        if not cold:a.output.mkdir(parents=True,exist_ok=False)
        r=restore(Path(snap['path']),a.bundle,a.output,cold)
        if cold:
            exact=discovery.read(a.output/'report.json')==r
            discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=discovery.sha(a.output/'report.json'),actual=r))
            require(exact,'exact cold source-free restore')
        else:discovery.dump(a.output/'report.json',r)
        return
    cold=a.phase=='readout-cold'
    if not cold:a.output.mkdir(parents=True,exist_ok=False)
    readout(a.bundle,a.restored,a.output,cold)


if __name__=='__main__':main()
