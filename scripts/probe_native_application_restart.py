"""Two separate invocations of real published WSP application, no teacher."""
import argparse
import hashlib
import json
from pathlib import Path
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.execution_device import resolve_device
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.social_learning import SocialPopulation
from vibeweights.native_application import NativeApplication
from vibeweights.native_application_checkpoint import save_native_checkpoint,restore_native_checkpoint
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_buffer_budget import exact_test_budget as buffer_budget
from vibeweights.fragment_multiport import pack_ports

PARTS=[[0,1,1],[1,1,1],[1,0,0]]
NEGATIVE=[[2,1,1],[1,1,1],[1,0,0]]
EXPECTED=(-1.,1.,1.)
VERIFIER=hashlib.sha256(b'fixed-independent-parity-reference-v1').hexdigest()
def require(ok,why):
    if not ok:raise ContractError(why)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase',choices=['save','restore'],required=True)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',required=True)
    a=p.parse_args();d=resolve_device(a.device)
    if a.phase=='save':a.output.mkdir(parents=True,exist_ok=False)
    db=Cooperation(a.output/'population.sqlite')
    kernel=LoopedParityCore(a.source,device=d)
    core=LoopedPortCore('w0',kernel,count=3,alphabet=(0,1),transport_sha256='1'*64)
    calls=[0]
    def oracle(v):
        calls[0]+=1
        return v==EXPECTED,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,EXPECTED))/3)
    try:
        if a.phase=='save':
            pop=SocialPopulation(db,[core],width=1,credit_policy='isolated-activation-v2',impulse_source_sha256='1'*64,
                reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
            payload=pack_ports(PARTS)
            pop.run('s','init',[1.],payload,oracle,oracle_id='parity',all_active=True,learn=False,recall=False)
            app=NativeApplication(pop,'s',oracle=oracle,oracle_id='parity',weight_budgets={str(d):kernel.required_weight_bytes},
                work_budget=exact_test_budget(pop,payload,['w0']),buffer_budget=buffer_budget(pop,payload,['w0']),diagnostic_all_active=True)
            app.prepare()
            positive=app.run('positive',[1.],PARTS,recall=False)
            negative=app.run('negative',[1.],NEGATIVE,recall=False)
            require(positive['verified'] and positive['output']==list(EXPECTED),'positive verified release')
            require(not negative['verified'] and negative['output'] is None,'negative withheld release')
            sha=save_native_checkpoint(app,verifier_sha256=VERIFIER)
            (a.output/'checkpoint.json').write_text(json.dumps({'status':'COMPLETED','device':str(d),'sha256':sha,'positive':positive,'negative':negative},sort_keys=True),encoding='utf-8')
        else:
            saved=json.loads((a.output/'checkpoint.json').read_text(encoding='utf-8'))
            require(saved.get('status')=='COMPLETED' and saved.get('device')==str(d),'checkpoint device binding')
            kernel.release_weights()
            app=restore_native_checkpoint(db,'s',saved['sha256'],cores=[core],oracle=oracle,oracle_id='parity',verifier_sha256=VERIFIER)
            try:app.run('positive',[1.],PARTS,recall=False)
            except ContractError as e:require('preparation required' in str(e),'unexpected refusal')
            else:raise ContractError('cold execution allowed')
            app.prepare()
            for name,parts in [('positive',PARTS),('negative',NEGATIVE)]:
                require(app.run(name,[1.],parts,recall=False)=={**saved[name],'historical':True},'historical receipt mismatch')
            require(calls[0]==0,'historical replay called verifier')
            result=app.run('new',[1.],PARTS,recall=False)
            require(result['verified'] and result['output']==list(EXPECTED) and calls[0]>0,'new verified release')
            new_sha=save_native_checkpoint(app,verifier_sha256=VERIFIER)
            require(new_sha!=saved['sha256'],'checkpoint did not advance')
            report={'status':'COMPLETED','device':str(d),'old_checkpoint':saved['sha256'],'new_checkpoint':new_sha,
                'positive':saved['positive'],'negative':saved['negative'],'exact_historical_replay':True,
                'new_verified':result,'verifier_calls_after_new':calls[0]}
            (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True),encoding='utf-8')
            print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=='__main__':main()
