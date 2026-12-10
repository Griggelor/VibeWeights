"""Resume dev304 evaluation from exact failed-run preheld materials.

No optimizer calls. The only change is the no-expert reference prompt limit.
Original training, ordinary expert prompt bounds, cohort and gates unchanged.
"""
import argparse,json,shutil
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_granite_intermediate_semantic import (ARMS,RULE,WIDTH,CAP,COHORT,SEED,STEPS,
    finish,SpanLatentExpert,load_source,model_hash,sha_file,dump,MODEL,REV)

PRIOR_HEAD='3d963f3c58ad8aa8f6479a9f8d96a929270eb993'
PRIOR_RUN=48114493719
PREHELD='a06c870235bc571bd8d24ecb1b3ce5a8893b54e2cba6a0f4267ba8df3aa84049'
SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
PINS={
 'intermediate':{'file':'1c0667d240548019bebaf9c78908802bdd6b1772a98568c2c4eb38e7468e9a51','state':'8785c9430fe2fede431f1c440cfef6047e1a43383cf2d45b31548bcec5014f15'},
 'intermediate-self':{'file':'fc077effe439e43d885a2a16d6ba50c8a7bcda70264cba76e655483c23882abc','state':'e62e6283de173251a2e94e8e195244c412e240ad21309233f0946ab40ca7ae86'},
 'final':{'file':'a7e17869b269a66e2c2ea1a093919e6d6f36c05a0c5726fdc1977292e570bb9b','state':'98a57afaf1044a692faca447f9bf0f393b10cdb98cd0fc2bd8e2dfe9203bde8d'},
}

def main():
    p=argparse.ArgumentParser();p.add_argument('--prior',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(status='FAILED',cohort=COHORT,resume_training_steps=0)
    try:
        prior=json.loads((a.prior/'report.json').read_text(encoding='utf-8'))
        pre=json.loads((a.prior/'preheld.json').read_text(encoding='utf-8'))
        if (prior['status']!='FAILED' or prior['error']!='RuntimeError: prompt budget'
            or prior['cohort']!=COHORT or prior['model']!=MODEL or prior['revision']!=REV
            or prior['source_state_before']!=SOURCE or prior['materials']!=PINS
            or prior['preheld_sha256']!=PREHELD or sha_file(a.prior/'preheld.json')!=PREHELD
            or pre!={'cohort':COHORT,'training':prior['training'],'materials':PINS}
            or set(prior['training'])!=set(ARMS)
            or any(t['steps']!=STEPS or t['native_gradient_steps']!=STEPS
                   or t['after']!=PINS[k]['state'] for k,t in prior['training'].items())):
            raise RuntimeError('prior training receipt mismatch')
        report=dict(prior)
        report.pop('error',None)
        report.update(resume_training_steps=0,prior_run=PRIOR_RUN,prior_head=PRIOR_HEAD,
            prior_report_sha256=sha_file(a.prior/'report.json'),reference_only_prefix_limit=256,
            ordinary_expert_prefix_limit=128)
        shutil.copyfile(a.prior/'report.json',a.output/'prior_failed_report.json')
        shutil.copyfile(a.prior/'preheld.json',a.output/'preheld.json')
        model,tok,_=load_source();start=model_hash(model)
        if start!=SOURCE or model.config.hidden_size!=prior['hidden_size']:
            raise RuntimeError('resume original source mismatch')
        experts={}
        for arm in ARMS:
            p=a.prior/(arm+'.safetensors');pin=PINS[arm]
            if sha_file(p)!=pin['file']:raise RuntimeError('prior material file mismatch')
            e=SpanLatentExpert(RULE,prior['hidden_size'],width=WIDTH,max_fraction=CAP)
            e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
            if model_hash(e)!=pin['state']:raise RuntimeError('prior material state mismatch')
            shutil.copyfile(p,a.output/p.name);experts[arm]=e
        finish(model,tok,experts,report,start)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(a.output/'report.json',report)
if __name__=='__main__':main()
