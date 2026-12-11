"""dev391: confirm dev388's exact full-sequence profile on independent CPU models."""
import argparse
from pathlib import Path
import probe_phi_avx2_sequence_gradient_parity as old
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash
CONTRACT='dev391-phi-avx2-cross-cpu-confirmation-v1'
REFERENCE='96b04e736a2a497584dbc1a083e5cdbb3bf4ece66b89d1c8eb803174e559c3bf'
PREVIOUS='c895184c88aad099f80f6bf531c9da969b8da8070c1f3663baa7d26cfc82c20d'
REPLICAS=('one','two','three')

def aggregate(folder,reference,previous,out):
    import torch
    from safetensors.torch import load_file
    p=read(previous/'report.json')
    require(sha_file(previous/'report.json')==PREVIOUS and p['contract']==old.CONTRACT
        and p['complete_exact'] and not p['distinct_cpu_models'] and not p['cross_cpu_profile_pass']
        and not p['historical_gate_waived'] and not p['admission'],'preserve exact dev388 bounded result')
    require(set(x.name for x in folder.iterdir())==set(REPLICAS),'all fixed fresh replicas')
    def load_result(d,name):
        require(set(x.name for x in d.iterdir())=={'report.json','backend.json','first-logits.safetensors'},'exact result members')
        r=read(d/'report.json');b=read(d/'backend.json')
        require(r['contract']==old.CONTRACT and r['status']=='COMPLETED' and r['profile']==old.PROFILE
            and r['upstream_profile_sha256']==old.PRIOR and r['upstream_gradient_pins']==old.GRADIENT_PINS
            and r['diagnostic_report_sha256']==old.recovery.PIN and not r['historical_gate_waived']
            and r['training_steps']==0 and not r['admission'] and b['replica']==name
            and b['capability']=='AVX2' and sha_file(d/'first-logits.safetensors')==r['first_logits_file_sha256'],
            'exact profile result binding')
        s=load_file(str(d/'first-logits.safetensors'))
        require(len(r['captures'])==60 and r['total_observed_steps']==168 and r['gradient_result']['gradient_calls']==8
            and set(s)=={c['key'] for c in r['captures']} and all(
            tensor_hash(s[c['key']])==c['step_logits_sha256'][0] and int(s[c['key']].argmax())==c['tokens'][0]
            and len(c['tokens'])==len(c['step_logits_sha256']) for c in r['captures']),'raw first logits and complete step receipts')
        return r,b,s
    a,base,x=load_result(reference,'one')
    require(sha_file(reference/'report.json')==REFERENCE and p['report_sha256']['one']==REFERENCE
        and base==p['backends']['one'],'exact previous reference')
    results={};backends={'reference':base}
    for name in REPLICAS:
        d=folder/name;r,b,y=load_result(d,name)
        results[name]=dict(report_sha256=sha_file(d/'report.json'),report_exact=a==r,
            first_vectors_exact=set(x)==set(y) and all(torch.equal(t,y[k]) for k,t in x.items()),
            sequence_exact=a['sequence_result']==r['sequence_result'] and a['captures']==r['captures'],
            gradients_exact=a['gradient_result']==r['gradient_result'])
        backends[name]=b
    exact=all(all(v[k] for k in ('report_exact','first_vectors_exact','sequence_exact','gradients_exact')) for v in results.values())
    cpus=sorted({b['cpu']['model name'] for b in backends.values()})
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=old.PROFILE,
        reference_sha256=REFERENCE,previous_sha256=PREVIOUS,results=results,backends=backends,
        cpu_models=cpus,complete_exact=exact,distinct_cpu_models=len(cpus)>1,
        cross_cpu_profile_pass=exact and len(cpus)>1,calls=60,observed_steps=168,gradient_calls=8,
        historical_gate_waived=False,training_steps=0,admission=False))
    require(exact,'all prospectively selected replicas must match')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('prior','transport','diagnostic','baseline','profile','gradient','material','reference','previous','output'):
        p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='run':
        old.execute(a.prior,a.transport,a.diagnostic,a.baseline,a.profile,a.gradient,a.output,a.replica)
    else:aggregate(a.material,a.reference,a.previous,a.output)
if __name__=='__main__':main()
