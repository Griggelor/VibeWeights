"""dev425: authenticated exact original ZIP staging and pre/cold shard binding."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import audit_phi_fresh_matched_epoch as independent
import probe_phi_fresh_frozen_assessment as core

REPO='Griggelor/VibeWeights'
BASE_ID=16522982341
PREFIX='fresh-assessment-'
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def valid_bearer(token):
    # RFC 6750 b64token, including JWT separators; excludes config metacharacters.
    return isinstance(token,str) and re.fullmatch(r'[A-Za-z0-9._~+/\-]+=*',token) is not None

def fetch(path,out):
    require(os.environ.get('GITHUB_REPOSITORY')==REPO and path.startswith('/repos/'+REPO+'/'),'exact repository API scope')
    token=os.environ.get('GH_TOKEN','')
    require(valid_bearer(token),'authenticated read-only artifact request')
    config='header = "Authorization: Bearer '+token+'"\nheader = "Accept: application/vnd.github+json"\n'
    cmd=['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https',
         '--max-time','600','--config','-','https://api.github.com'+path]
    with out.open('wb') as f:
        subprocess.run(cmd,input=config.encode(),stdout=f,check=True)
def live_index(expected):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'data.json'
        fetch(f'/repos/{REPO}/actions/runs/{independent.RUN}',path);r=json.loads(path.read_text())
        require(r['id']==independent.RUN and r['head_sha']==independent.HEAD
                and r['status']=='completed' and r['conclusion']=='success','live exact completed active study')
        fetch(f'/repos/{REPO}/actions/runs/{independent.RUN}/artifacts?per_page=100',path);a=json.loads(path.read_text())
        require(a['total_count']==len(a['artifacts'])==16,'all actual original artifacts')
        actual=independent.check_index(dict(run_id=r['id'],head_sha=r['head_sha'],conclusion=r['conclusion'],
                                            artifacts=a['artifacts']))
        keys=('id','name','digest','expired')
        require({k:{f:v[f] for f in keys} for k,v in actual.items()}==
                {k:{f:v[f] for f in keys} for k,v in expected.items()},'exact live API and committed original index')
def get_zip(id,digest,path):
    require(type(id) is int and id>0 and independent.digest(digest) and not path.exists(),'fixed original artifact and fresh output')
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        tmp=Path(d)/'original.zip'
        fetch(f'/repos/{REPO}/actions/artifacts/{id}/zip',tmp)
        with independent.checked_zip(tmp,digest):pass
        tmp.rename(path)
def bind_shards(folder,out):
    names={f'{s}-{i}' for s in core.SPLITS for i in core.SHARDS}
    expected={PREFIX+n+suffix for n in names for suffix in ('','-pre-cold')}
    require({p.name for p in folder.iterdir()}==expected,'all sixteen original artifact directories')
    require(not out.exists(),'fresh aggregate input')
    for n in sorted(names):
        pre=folder/(PREFIX+n+'-pre-cold');final=folder/(PREFIX+n)
        require({p.name for p in pre.iterdir()}=={'report.json'} and
                {p.name for p in final.iterdir()}=={'report.json','cold.json'},'exact pre/final members')
        p=pre/'report.json';f=final/'report.json';c=core.read(final/'cold.json')
        require(p.read_bytes()==f.read_bytes() and c==dict(cold_exact=True,report_sha256=core.sha(f),
            training_steps=0,actual=core.read(f)),'byte-exact pre-cold and strict cold report')
    out.mkdir()
    for n in sorted(names):
        (folder/(PREFIX+n)).rename(out/n)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('materials','baseline','bind-shards'))
    p.add_argument('--folder',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    g=core.gate();require(g is not None,'BLOCKED: separate explicit descriptive authorization required')
    if a.phase=='bind-shards':
        require(a.folder is not None,'explicit shard folder');bind_shards(a.folder,a.output);return
    review,records=g
    live_index(records)
    if a.phase=='baseline':
        get_zip(BASE_ID,independent.BASE_ZIP,a.output);independent.baseline(a.output);return
    require(not a.output.exists(),'fresh exact original material folder')
    a.output.mkdir()
    for v in core.final_pins(review).values():
        get_zip(v['artifact_id'],v['zip_sha256'],a.output/f"github-actions-artifact-{v['artifact_id']}.zip")
if __name__=='__main__':main()
