"""dev390: prospective explicit CPU profile semantic baseline, no learning."""
import argparse
from pathlib import Path
import probe_phi_format_bound_semantic_baseline as task
import probe_phi_readonly_gradient_preflight as prior
import probe_phi_avx2_sequence_gradient_parity as profile
import probe_phi_native_backend_diagnostic as backend
from probe_native_bootstrap_comparison import read,dump,sha_file,require
CONTRACT='dev390-phi-profile-semantic-baseline-v1'

def prepare(baseline,transport):
    from huggingface_hub import snapshot_download
    b=prior.dependency(baseline,transport);s=b['source']
    path=Path(snapshot_download(repo_id=s['repo'],revision=s['revision'],allow_patterns=list(s['files'])))
    require(path.name==s['revision'] and all(sha_file(path/n)==h for n,h in s['files'].items()),
        'exact pinned frozen native source')

def execute(negative,transport,baseline,profile_dir,grad,replica,out):
    profile.verify_profile();profile.dependencies(profile_dir,grad)
    old=prior.dependency(baseline,transport)
    new=task.execute(negative,transport,offline=True)
    require(new['source']==old['source'] and new['cohort']==old['cohort']==task.COHORT
        and new['initial_adapter_sha256']==old['initial_adapter_sha256']
        and new['target_tokens']==old['target_tokens'] and new['practice_tokens']==old['practice_tokens']
        and new['source_unchanged'] and not new['held_model_read'] and new['training_steps']==0
        and not new['admission'] and not new['dev372_gate_waiver']
        and task.previous.baseline_summary(new['validation']['rows'])==new['validation']['summary']
        and task.previous.baseline_gate(new['validation']['summary'])==new['positive_control_gate'],
        'exact same prospective task ABI and recomputed semantic criteria')
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=profile.PROFILE,
        upstream_profile_sha256=profile.PRIOR,upstream_gradient_pins=profile.GRADIENT_PINS,
        historical_baseline_pins=prior.PINS,baseline=new,
        historical_report_exact=new==old,
        historical_validation_rows_exact=sum(a==b for a,b in zip(new['validation']['rows'],old['validation']['rows'])),
        positive_control_gate=new['positive_control_gate'],held_model_read=False,training_steps=0,
        historical_gate_waived=False,admission=False))
    dump(out/'backend.json',dict(replica=replica,**backend.backend.cpu_receipt()))

def aggregate(folder,out):
    require(set(p.name for p in folder.iterdir())=={'one','two'},'two independent profile baselines')
    reports={};backends={}
    for name in ('one','two'):
        d=folder/name;require(set(p.name for p in d.iterdir())=={'report.json','backend.json'},'exact result members')
        r=read(d/'report.json');b=read(d/'backend.json');v=r['baseline']
        require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['profile']==profile.PROFILE
            and r['upstream_profile_sha256']==profile.PRIOR and r['upstream_gradient_pins']==profile.GRADIENT_PINS
            and r['historical_baseline_pins']==prior.PINS and not r['historical_gate_waived'] and not r['admission']
            and r['training_steps']==0 and not r['held_model_read'] and b['replica']==name and b['capability']=='AVX2'
            and v['contract']==task.CONTRACT and v['cohort']==task.COHORT and v['source_unchanged']
            and v['training_steps']==0 and not v['held_model_read'] and not v['admission']
            and len(v['validation']['rows'])==16
            and task.previous.baseline_summary(v['validation']['rows'])==v['validation']['summary']
            and r['positive_control_gate']==v['positive_control_gate']==task.previous.baseline_gate(v['validation']['summary']),
            'exact baseline profile receipt and unchanged qualification thresholds')
        reports[name]=r;backends[name]=b
    a,b=reports['one'],reports['two'];exact=a==b
    distinct=backends['one']['cpu'].get('model name')!=backends['two']['cpu'].get('model name')
    positive=all(r['positive_control_gate'] for r in reports.values())
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=profile.PROFILE,
        reports={k:sha_file(folder/k/'report.json') for k in reports},backends=backends,
        baseline_exact=exact,distinct_cpu_models=distinct,positive_control_gate=positive,
        bounded_profile_baseline_pass=exact and distinct and positive,
        summaries={k:r['baseline']['validation']['summary'] for k,r in reports.items()},
        historical_exact={k:r['historical_report_exact'] for k,r in reports.items()},
        training_steps=0,held_model_read=False,historical_gate_waived=False,
        historical_dev376_activated=False,admission=False))
    require(exact,'new profile baseline not exactly reproducible')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','run','aggregate'))
    for k in ('negative','transport','baseline','profile','gradient','material','output'):
        p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=('one','two'))
    a=p.parse_args()
    if a.phase=='prepare':
        require(a.baseline is not None and a.transport is not None,'source preparation dependencies')
        prepare(a.baseline,a.transport);return
    require(a.output is not None,'explicit output')
    if a.phase=='run':
        require(all(v is not None for v in (a.negative,a.transport,a.baseline,a.profile,a.gradient,a.replica)),'explicit dependencies')
        execute(a.negative,a.transport,a.baseline,a.profile,a.gradient,a.replica,a.output)
    else:
        require(a.material is not None,'explicit material');aggregate(a.material,a.output)
if __name__=='__main__':main()
