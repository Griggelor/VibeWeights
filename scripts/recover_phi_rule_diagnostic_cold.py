"""dev371: recover only the exact interrupted dev344 cold phase."""
import argparse
import shutil
from pathlib import Path
from probe_native_bootstrap_comparison import read,sha_file,require,MODELS

PIN='cb61846a9881adfb63966a2556c640c499ea1dc41bfaa7e0e3c75900b1357183'

def validate(prior):
    require(set(p.name for p in prior.iterdir())=={'report.json'} and sha_file(prior/'report.json')==PIN,
            'exact interrupted dev344 report only')
    r=read(prior/'report.json');s=r['source'];spec=MODELS['phi']
    require(r['contract']=='dev344-frozen-rule-causal-diagnosis-v1' and r['status']=='COMPLETED'
        and r['source_and_material_unchanged'] and r['training_steps']==0 and not r['admission']
        and r['retrospective_only'] and r['summary']['practice']['paired_likelihood']==0
        and r['summary']['held']['paired_likelihood']==0,'negative diagnostic preserved')
    require(s['repo']==spec['repo'] and s['revision']==spec['revision']
        and all(s['files'].get(k)==v for k,v in spec['weights'].items())
        and all(Path(n).name==n and n.endswith(('.json','.txt','.safetensors','.md')) or n=='LICENSE'
                for n in s['files']),'pinned safe source file identities')
    return r

def prepare(prior,out):
    from huggingface_hub import snapshot_download
    r=validate(prior);s=r['source']
    path=Path(snapshot_download(repo_id=s['repo'],revision=s['revision'],allow_patterns=list(s['files'])))
    require(path.name==s['revision'] and all(sha_file(path/n)==h for n,h in s['files'].items()),
            'exact pre-cold source file material')
    out.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(prior/'report.json',out/'report.json')
    require(sha_file(out/'report.json')==PIN,'exact report copy')

def verify(out):
    require(sha_file(out/'report.json')==PIN,'original report unchanged')
    r=read(out/'report.json');c=read(out/'cold.json')
    require(c['cold_exact'] and c['training_steps']==0 and c['report_sha256']==PIN and c['actual']==r,
            'exact independent diagnostic cold recovery')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','verify'))
    p.add_argument('--prior',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.phase=='prepare':
        require(a.prior is not None,'explicit prior report');prepare(a.prior,a.output)
    else:verify(a.output)

if __name__=='__main__':main()
