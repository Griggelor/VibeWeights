"""Authenticated, read-only execution of the unchanged dev427 saved-data auditor."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import audit_phi_frozen_descriptive_assessment as audit
import audit_phi_fresh_matched_epoch as train
from stage_phi_frozen_assessment import fetch,get_zip,BASE_ID,live_index

RUN=48984761729
HEAD='d4ff3d11d87387d98b7da1105b8ec0463a9a21f1'
AUDITOR='2cb166c92b783a78fd0d660c0f508eb6b48db18a'
REPO='Griggelor/VibeWeights'
def main():
    source=Path(audit.__file__).read_bytes()
    audit.require(hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()==AUDITOR,'immutable dev427 auditor')
    training_audit=Path('evidence/v08-dev423-complete-audit.json')
    training_index=Path('evidence/v08-dev417-original-artifacts.json')
    audit.require(train.file_sha(training_audit)==audit.AUDIT_SHA and train.file_sha(training_index)==audit.INDEX_SHA,'exact training evidence')
    live_index(train.check_index(json.loads(training_index.read_text())))
    out=Path('independent-assessment-audit');out.mkdir()
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d);p=folder/'api.json'
        fetch(f'/repos/{REPO}/actions/runs/{RUN}',p)
        run=json.loads(p.read_text())
        audit.require(run['status']=='completed' and run['id']==RUN and run['head_sha']==HEAD and run['conclusion']=='success','exact completed assessment')
        fetch(f'/repos/{REPO}/actions/runs/{RUN}/artifacts?per_page=100',p)
        data=json.loads(p.read_text())
        audit.require(data['total_count']==len(data['artifacts'])==17,'all original assessment ZIPs')
        index=dict(run_id=RUN,head_sha=HEAD,conclusion=run['conclusion'],artifacts=sorted([{k:v[k] for k in ('id','name','digest','expired')} for v in data['artifacts']],key=lambda v:v['name']))
        records=audit.records(index,RUN,HEAD)
        idx=out/'assessment-index.json';idx.write_text(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        for v in records.values():
            get_zip(v['id'],v['digest'][7:],folder/f"github-actions-artifact-{v['id']}.zip")
        base=folder/'baseline.zip';get_zip(BASE_ID,train.BASE_ZIP,base)
        report=audit.audit(SimpleNamespace(folder=folder,index=idx,training_audit=training_audit,training_index=training_index,baseline=base,run=RUN,head=HEAD))
        f=out/'audit.json';f.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        for file in (idx,f):
            print('AUDIT_SHA256',file.name,train.file_sha(file),flush=True)
        print(json.dumps(report['results'],sort_keys=True),flush=True)
if __name__=='__main__':main()
