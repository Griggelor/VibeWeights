"""Actual matched native Phi optimization trajectory on original dev502 lesson."""
import argparse
from pathlib import Path
from probe_causal_offspring_pilot import load_original,input_material,checked_examples,ZIP_SHA
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import dump
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_approximate_trajectory import compare
def run(path,output):
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(523)
    output.mkdir(parents=True,exist_ok=False)
    r,bundle,compiled,db,tensors=input_material(path,output)
    m,t,info=load_candidate('phi',offline=True,expected=r['source'])
    before=model_hash(m);require(before==r['source']['state_sha256'],'exact source')
    ex=checked_examples(t,info,compiled,'rule-only',tensors,r)[0]
    result=dict(contract='dev523-native-approximate-trajectory-v1',status='IN_PROGRESS',source=info,
        source_archive_sha256=ZIP_SHA,lesson_id=ex['lesson_id'],training_steps=0,admission=False)
    dump(output/'report.json',result)
    receipt=compare(TargetTailReplay(m,[ex]),permit_approximate_research=True)
    require(model_hash(m)==before,'exact source restored')
    result.update(status='COMPLETED',receipt=receipt,source_unchanged=True,training_steps=receipt['training_steps'])
    dump(output/'report.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','run'),required=True)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        import torch
        torch.set_num_threads(2);_,r=load_original(a.archive);load_candidate('phi',expected=r['source'])
    else:run(a.archive,a.output)
