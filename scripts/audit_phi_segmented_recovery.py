"""dev407: offline independent audit of exact original dev392 plus recovered dev401 arm.
No model execution, evaluation, threshold tuning or automatic activation.
"""
import argparse,json
from pathlib import Path
import audit_phi_profile_learning as original

CONTRACT='dev407-independent-recovery-audit-v1'
AUDIT_BLOB='72cde039124d876bbf578c3dcf3b7dd8e4c6a892'
MANIFEST_SHA='5aa430a492b340bc116e22ebfcb28cc9c73fcabb9e8f8c43130d04d3f4825108'
BASELINE_ZIP='41916f08675f1b46fb76248670eb3c19e42e82c0393616a28f30def1e104b6ab'
PARTIAL_ZIP='4cba059a7b84aeed8a72b947a24dc2104afb46fe4539959eaffefcf7d2ac0751'
PARTIAL_PROGRESS='ea7f93c7369f4caadbbe812d10791a7d7eeefcbce6de5b8bdb288b250bfef283'
PARTIAL_LAST='a11c2c786bb4b2d5cc69fdff22a36a52ac77a39e02be0b4a97f4b7993a382298'
ORIGINAL_RUN=48810880780
RECOVERY_RUN=48873005648
ORIGINALS={
 'trained-ce-a':(16548772009,'f143a0fa8f1fb45b3e066ce63a1defd71a379d08dbf4bafd43c0e5d0b3cacdf1'),
 'trained-ce-a-control':(16548295404,'033e9517febaacf7ab925556bb7c5f9f1259668084ba1095829cb5104cb315a9'),
 'trained-ce-b':(16545054366,'ec4943e21ee7247283b25584a1a319e1ee05488ef2cb429bdd614d637a4544a7'),
 'trained-ce-b-control':(16547025701,'923e28a80433265eedf610e91ad524951f0457da11fbd999259441a9bb6a2569'),
 'trained-contrastive-a':(16555343028,'a81c43a752c832474e5d374fea09d49e6499b2223130264a80058ed6d7b2e331'),
 'trained-contrastive-a-control':(16556405437,'6eb384a9dfb7a237a7179fa9119e6211fb1d2ea9b229149c9e81bd410676b681'),
 'trained-contrastive-b':(16557754235,'120796fc119033686bf6930e1e29439711d0601e4dba13d6f2e0b2882c20d3fa')}
require=original.require

def meta(r):
    return {k:v for k,v in r.items() if k not in ('steps','training_steps')}

def bind_prefix(partial,checkpoint,final_progress,final,checkpoint_hash):
    require(partial['status']=='FAILED' and partial['training_steps']==len(partial['steps'])==28,
        'interrupted original receipt count')
    require(checkpoint['contract']=='dev401-phi-segmented-recovery-v1' and checkpoint['status']=='CHECKPOINT'
        and checkpoint['progress_sha256']==PARTIAL_PROGRESS and checkpoint['manifest_sha256']==MANIFEST_SHA
        and checkpoint['steps_completed']==16,'checkpoint contract')
    c=checkpoint['progress']
    require(c['training_steps']==len(c['steps'])==16 and meta(c)==meta(partial)==meta(final_progress),
        'unchanged interrupted and checkpoint metadata')
    require(final_progress['training_steps']==len(final_progress['steps'])==32
        and final['training_steps']==len(final['steps'])==32 and final['status']=='COMPLETED'
        and final_progress['steps']==final['steps'],'complete recovered receipt')
    require(c['steps']==partial['steps'][:16]==final['steps'][:16]
        and partial['steps']==final['steps'][:28],'exact interrupted and checkpoint prefixes')
    require(checkpoint_hash==checkpoint['state_sha256']==c['steps'][-1]['after']==final['steps'][16]['before'],
        'actual checkpoint state and next-step binding')

def audit(folder,baseline,manifest,checkpoint,partial,recovered,checkpoint_zip_sha,recovered_zip_sha,out):
    require(original.gitblob(Path(original.__file__).read_bytes())==AUDIT_BLOB,'immutable independent auditor')
    require(original.hexhash(checkpoint_zip_sha) and original.hexhash(recovered_zip_sha)
        and checkpoint_zip_sha!=recovered_zip_sha,'explicit independently retrieved new archive digests')
    raw=manifest.read_bytes()
    require(original.gitblob(raw)==original.ACTIVE_MANIFEST_BLOB and original.sha(raw)==MANIFEST_SHA,
        'exact active manifest')
    m=json.loads(raw);require(m['qualified'] and not m['historical']['dev376_activated'],'separate qualified profile')
    bs,bza=original.unpack(baseline,('report.json','backend.json'))
    require(bza['zip_sha256']==BASELINE_ZIP and original.sha(bs['report.json'])==original.BASELINE_SHA,'exact original baseline')
    b=json.loads(bs['report.json'])['baseline']
    require(b['cohort']==original.task.COHORT and b['positive_control_gate'] and not b['held_model_read'],'positive baseline')
    require({p.name for p in folder.iterdir()}=={k+'.zip' for k in ORIGINALS},'exact seven unchanged original archives')
    material={};audits={}
    for method in original.METHODS:
        material[method]={};audits[method]={}
        for arm in original.ARMS:
            key=f'trained-{method}-{arm}'
            if key not in ORIGINALS:continue
            aid,digest=ORIGINALS[key]
            receipt,record=original.audit_train(folder/(key+'.zip'),b,MANIFEST_SHA,method,arm)
            require(record['archive']['zip_sha256']==digest,'exact original training ZIP')
            material[method][arm]=receipt
            audits[method][arm]=dict(run=ORIGINAL_RUN,artifact_id=aid,**record)
    fs,pa=original.unpack(partial,('progress.json',))
    require(pa['zip_sha256']==PARTIAL_ZIP and original.sha(fs['progress.json'])==PARTIAL_PROGRESS,'exact interrupted original')
    pr=json.loads(fs['progress.json'])
    require(pr['contract']==original.TRAIN_CONTRACT and pr['cohort']==original.task.COHORT
        and pr['method']=='contrastive' and pr['arm']=='b-control'
        and pr['prerequisites_sha256']==MANIFEST_SHA and pr['source']==b['source']
        and pr['initial_adapter_sha256']==b['initial_adapter_sha256'] and not pr['held_model_read'] and not pr['admission'],
        'exact original interrupted scope')
    last=pr['initial_adapter_sha256'];wanted=original.schedule()
    for step,(epoch,row) in zip(pr['steps'],wanted):last=original.audit_step(step,epoch,row,'b-control','contrastive',last,b['target_tokens'])
    require(last==PARTIAL_LAST,'exact interrupted final receipt')
    cs,ca=original.unpack(checkpoint,('checkpoint.json','checkpoint.safetensors'))
    require(ca['zip_sha256']==checkpoint_zip_sha,'checkpoint ZIP digest')
    cp=json.loads(cs['checkpoint.json'])
    ch,shapes=original.state_hash(cs['checkpoint.safetensors'])
    require(cp['file_sha256']==original.sha(cs['checkpoint.safetensors']),'actual checkpoint file')
    rs,ra=original.unpack(recovered,('progress.json','preheld.json','adapter.safetensors'))
    require(ra['zip_sha256']==recovered_zip_sha,'recovered ZIP digest')
    fp=json.loads(rs['progress.json']);fr=json.loads(rs['preheld.json'])
    bind_prefix(pr,cp,fp,fr,ch)
    receipt,record=original.audit_train(recovered,b,MANIFEST_SHA,'contrastive','b-control')
    require(record['shapes']==shapes,'unchanged checkpoint/final tensor schema')
    material['contrastive']['b-control']=receipt
    audits['contrastive']['b-control']=dict(run=RECOVERY_RUN,**record)
    require(all(set(v)==set(original.ARMS) and len({q['state_sha256'] for q in v.values()})==4
        for v in material.values()),'all eight distinct within-method frozen arms')
    result=dict(contract=CONTRACT,status='COMPLETED',original_run=ORIGINAL_RUN,recovery_run=RECOVERY_RUN,
        active_manifest_sha256=MANIFEST_SHA,baseline=bza,partial=pa,checkpoint=ca,recovered=ra,
        checkpoint_state_sha256=ch,original_interrupted_steps=28,checkpoint_steps=16,
        complete_frozen_training_receipts=256,replayed_prefix_exact=True,material=material,training=audits,
        model_executed=False,validation_executed=False,held_executed=False,
        historical_gate_waived=False,assessment_authorized=False,admission=False)
    require(not out.exists(),'fresh independent audit output')
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def main():
    p=argparse.ArgumentParser()
    for k in ('folder','baseline','manifest','checkpoint','partial','recovered','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--checkpoint-zip-sha',required=True);p.add_argument('--recovered-zip-sha',required=True)
    a=p.parse_args();audit(a.folder,a.baseline,a.manifest,a.checkpoint,a.partial,a.recovered,a.checkpoint_zip_sha,a.recovered_zip_sha,a.output)
if __name__=='__main__':main()
