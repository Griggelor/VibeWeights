"""Original distinct same-host Theta evidence audit; no checkpoint download or training."""
import argparse,hashlib,json,math,tempfile,zipfile
from pathlib import Path
import torch
from safetensors.torch import load_file
import probe_theta_reference_roundtrip as ref
import probe_theta_latent_functional_learning as dev351
import probe_theta_same_host_functional_learning as fresh
PINS={
    'historical':'afeeb54261a29e7214673163b601e01a0002259464b123f788d9d1cc79f4e805',
    'reference':'ca482a6886394024ea1fe4333d2990837c49a24187ef2dcc6b8bc5b5d44d4024',
    'pre_cold':'69aa872084469ead0fec243e10a37ebd8ee68fbee3a77e261d29543f7d7eb40e',
    'final':'baa6813e9006c273760b17fe2e29bab9615a398e1cbb7a360de9d12f73c7ede0',
    'diagnostic':'ef218856c7190ad27c607c9233a979fc2d8a2ac32dc214028fd17969f8ad8849'}
require=ref.require
def sha(data):return hashlib.sha256(data).hexdigest()
def members(path,kind,expected):
    require(path.stat().st_size<=32*1024**2 and sha(path.read_bytes())==PINS[kind],'exact pinned ZIP '+kind)
    with zipfile.ZipFile(path) as z:
        files=[x for x in z.infolist() if not x.is_dir()]
        require(len(files)==len(expected) and {x.filename for x in files}==expected
            and sum(x.file_size for x in files)<=32*1024**2 and z.testzip() is None,'exact archive member set '+kind)
        return {x.filename:z.read(x) for x in files}

def audit(paths):
    reference=set(dev351.PINS);refnames={'reference/'+n for n in reference}
    fitnames={'fit/'+n for n in ('preheld.json','report.json','material.safetensors')}
    old=members(paths['historical'],'historical',reference)
    prefit=members(paths['reference'],'reference',reference)
    pre=members(paths['pre_cold'],'pre_cold',refnames|fitnames)
    final=members(paths['final'],'final',refnames|fitnames|{'fit/cold.json'})
    diag=members(paths['diagnostic'],'diagnostic',{'default.json','avx2.json'})
    require(all(final[n]==v for n,v in pre.items()) and all(final['reference/'+n]==v for n,v in prefit.items()),
        'exact prefit, pre-cold and final byte preservation')
    for raw in diag.values():
        d=json.loads(raw)
        require(d['contract']=='dev351-decoder-parity-diagnostic-v1' and d['training_steps']==0
            and not d['original_gate_changed'] and not d['admission']
            and not d['original_vs_combined_latent']['exact'] and not d['original_vs_combined_weight']['exact']
            and all(x['high_vs_low']['exact'] and not x['saved_vs_high']['exact'] for x in d['decode_comparisons'].values()),
            'original separate diagnostic outcome')
    with tempfile.TemporaryDirectory() as td:
        root=Path(td);historical=root/'historical';prior=root/'reference';historical.mkdir();prior.mkdir()
        for n,v in old.items():(historical/n).write_bytes(v)
        for n,v in prefit.items():(prior/n).write_bytes(v)
        pins,r,s,w,z,v=fresh.fresh_dependency(prior,historical)
        preheld=json.loads(final['fit/preheld.json']);report=json.loads(final['fit/report.json']);cold=json.loads(final['fit/cold.json'])
        require(report['contract']==preheld['contract']==cold['contract']==fresh.CONTRACT
            and report['status']=='COMPLETED' and report['fresh_prior_pins']==preheld['fresh_prior_pins']==pins
            and report['historical_prior_pins']==preheld['historical_prior_pins']==dev351.PINS
            and not report['historical_dev351_reproduced'] and not report['original_gate_changed']
            and not cold['historical_dev351_reproduced'] and not cold['original_gate_changed']
            and cold['cold_exact'] and cold['training_steps']==0 and cold['report_sha256']==sha(final['fit/report.json'])
            and all(report[k]==value for k,value in cold['actual'].items())
            and report['training_steps']==preheld['training_steps']==2*dev351.STEPS
            and report['preheld_sha256']==sha(final['fit/preheld.json'])
            and preheld['material_sha256']==sha(final['fit/material.safetensors'])
            and report['theta_state_sha256']==r['theta_state_sha256'] and report['source_and_theta_unchanged']
            and not report['admission'] and not report['semantic_gain_pass'] and not report['assimilation_pass'],
            'exact distinct experiment and original cold binding')
        matpath=root/'material.safetensors';matpath.write_bytes(final['fit/material.safetensors']);m=load_file(str(matpath))
        require(set(m)=={'latent','latent_weight','direct_weight'} and ref.state_digest(m)==report['final_material_state_sha256']
            and m['latent'].shape==z.shape and m['latent'].dtype==z.dtype and bool(torch.isfinite(m['latent']).all())
            and report['initial_latent_sha256']==ref.vector_digest(z)
            and report['initial_sha256']==ref.vector_digest(w[ref.KEY])
            and report['source_sha256']==ref.vector_digest(s[ref.KEY]),'exact saved final material and initial digests')
        for k in ('latent_weight','direct_weight'):ref.validate(s,{ref.KEY:m[k]})
        require(report['active_latent_elements']==64*128 and report['direct_elements']==w[ref.KEY].numel()
            and int((z!=m['latent']).sum())<=report['active_latent_elements']
            and preheld['step_fraction']==dev351.STEP_FRACTION,'bounded recorded latent support')
        for kind,start,end in [('latent',z,m['latent']),('direct',w[ref.KEY],m['direct_weight'])]:
            steps=preheld['steps'][kind];scale=preheld['step_scales'][kind]
            require(len(steps)==dev351.STEPS and math.isfinite(scale) and scale>0,'complete bounded step chain')
            prior_hash=ref.vector_digest(start)
            for step in steps:
                require(step['before_sha256']==prior_hash and math.isfinite(step['pre_loss']) and step['pre_loss']>=0
                    and math.isfinite(step['gradient_norm']) and step['gradient_norm']>0
                    and math.isfinite(step['update_norm']) and 0<step['update_norm']<=scale*(1+1e-5),'exact recorded step chain')
                prior_hash=step['after_sha256']
            require(prior_hash==ref.vector_digest(end),'exact final step digest')
        torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
        actual=dev351.assess(s[ref.KEY],{'original':s[ref.KEY],'initial':w[ref.KEY],
            'latent':m['latent_weight'],'direct':m['direct_weight']})
        comparison={}
        for split,vals in actual.items():
            saved=report['measurements'][split]
            require(vals['input_sha256']==saved['input_sha256'],'exact held input regeneration')
            comparison[split]=dict(target_exact=vals['target_sha256']==saved['target_sha256'],arms={})
            for arm,x in vals['arms'].items():
                y=saved['arms'][arm]
                comparison[split]['arms'][arm]=dict(output_exact=x['output_sha256']==y['output_sha256'],
                    metrics_exact=x['metrics']==y['metrics'],saved_relative_l2=y['metrics']['relative_l2'],
                    recomputed_relative_l2=x['metrics']['relative_l2'],
                    absolute_relative_l2_difference=abs(x['metrics']['relative_l2']-y['metrics']['relative_l2']))
        return dict(contract='dev351-distinct-same-host-original-audit-v1',pins=PINS,
            archive_member_sha256={k:{n:sha(v) for n,v in files.items()} for k,files in
                [('historical',old),('reference',prefit),('pre_cold',pre),('final',final),('diagnostic',diag)]},
            exact_original_bytes=True,exact_recorded_step_chain=True,gradient_steps_reexecuted=False,
            original_same_host_cold_attested=True,decoder_reexecuted=False,cross_host_functional_readout=comparison,
            original_gate_changed=False,historical_dev351_reproduced=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in PINS:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=audit({k:getattr(a,k) for k in PINS})
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='archive_member_sha256'},sort_keys=True))
