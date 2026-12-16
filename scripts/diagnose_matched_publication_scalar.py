"""Separate diagnostic after the original dev653 strict audit refused."""
import argparse,json,platform
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import require
from audit_matched_publication_intervention import review_world,summarize_pair,WORLDS

def main():
    p=argparse.ArgumentParser()
    for k in WORLDS:
        p.add_argument('--'+k,type=Path,required=True);p.add_argument('--'+k+'-sha',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    worlds={};attempts={}
    for k in WORLDS:
        args=(getattr(a,k),getattr(a,k+'_sha'),k)
        attempts[k]={}
        try:
            review_world(*args);attempts[k]['strict']=dict(passed=True)
        except ContractError as e:attempts[k]['strict']=dict(passed=False,error=str(e))
        try:
            worlds[k]=review_world(*args,portable=True)
            attempts[k]['portable_scalar']=dict(passed=True)
        except ContractError as e:attempts[k]['portable_scalar']=dict(passed=False,error=str(e))
    complete=set(worlds)==set(WORLDS)
    report=dict(contract='dev655-matched-publication-four-head-scalar-diagnostic-v1',
        environment=dict(torch=torch.__version__,platform=platform.platform()),attempts=attempts,worlds=worlds,
        paired=summarize_pair(worlds) if complete else None,complete=complete,original_strict_failure_preserved=True,
        historical_strict_gate_changed=False,weight_tolerance=False,private_text_classified=False,admission=False)
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='worlds'},sort_keys=True))
    require(complete,'both separate exact-material scalar diagnostic worlds required')
if __name__=='__main__':main()
