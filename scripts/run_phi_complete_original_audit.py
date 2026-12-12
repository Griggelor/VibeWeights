"""Read-only authenticated exact dev417 originals, execute immutable dev423 auditor."""
import hashlib
import json
from pathlib import Path
import tempfile
import audit_phi_fresh_matched_epoch as independent
from stage_phi_frozen_assessment import fetch,get_zip,live_index,BASE_ID

def main():
    source=Path(independent.__file__).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()=='6c65f1a799f0ceb0d221aa416bbbc84a3d7a9869'
    out=Path('complete-audit');out.mkdir()
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d);p=folder/'api.json'
        fetch('/repos/Griggelor/VibeWeights/actions/runs/48962961642',p)
        run=json.loads(p.read_text())
        independent.require(run['status']=='completed','completed original run')
        fetch('/repos/Griggelor/VibeWeights/actions/runs/48962961642/artifacts?per_page=100',p)
        data=json.loads(p.read_text())
        independent.require(data['total_count']==len(data['artifacts'])==16,'all sixteen original artifacts')
        index=dict(run_id=run['id'],head_sha=run['head_sha'],conclusion=run['conclusion'],
                   artifacts=sorted([{k:v[k] for k in ('id','name','digest','expired')} for v in data['artifacts']],key=lambda v:v['name']))
        records=independent.check_index(index);live_index(records)
        for v in records.values():
            get_zip(v['id'],v['digest'][7:],folder/f"github-actions-artifact-{v['id']}.zip")
        base=folder/'baseline.zip';get_zip(BASE_ID,independent.BASE_ZIP,base)
        report=independent.audit(folder,index,base)
        for name,value in [('v08-dev417-original-artifacts.json',index),('v08-dev423-complete-audit.json',report)]:
            f=out/name;f.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
            print('AUDIT_SHA256 '+name+' '+independent.file_sha(f),flush=True)
            # Public synthetic evidence only; chunked ASCII transfer for read-only connector.
            raw=f.read_bytes().hex()
            for i in range(0,len(raw),4000):
                print('AUDIT_HEX '+name+' '+str(i//4000)+' '+raw[i:i+4000],flush=True)
if __name__=='__main__':main()
