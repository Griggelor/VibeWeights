"""Actual pinned Phi native tail replay parity on one original dev502 lesson.
No optimizer, child, held evaluation, or training authority.
"""
import argparse,json,hashlib
from pathlib import Path
from probe_causal_offspring_pilot import load_original,input_material,checked_examples,ZIP_SHA
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import dump
from vibeweights.native_last_projection_replay import LastProjectionReplay
def run(path,output):
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(518)
    output.mkdir(parents=True,exist_ok=False)
    report,bundle,compiled,db,tensors=input_material(path,output)
    m,t,info=load_candidate('phi',offline=True,expected=report['source'])
    before=model_hash(m);require(before==report['source']['state_sha256'],'exact source')
    ex=checked_examples(t,info,compiled,'rule-only',tensors,report)[0]
    result=dict(contract='dev518-actual-native-tail-parity-v1',status='IN_PROGRESS',source=info,
                source_archive_sha256=ZIP_SHA,lesson_id=ex['lesson_id'],prompt_tokens=ex['prompt_tokens'],
                target_tokens=ex['target_ids'].numel(),training_steps=0,admission=False)
    dump(output/'report.json',result)
    cache=LastProjectionReplay(m,[ex])
    receipt=cache.verify_gradients()
    require(model_hash(m)==before,'exact frozen native parent')
    result.update(status='COMPLETED',receipt=receipt,source_unchanged=True,full_native_fit_performed=False,
                  scope='one actual original lesson, not full curriculum or training parity')
    dump(output/'report.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','run'),required=True)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        import torch
        torch.set_num_threads(2);_,r=load_original(a.archive);load_candidate('phi',expected=r['source'])
    else:run(a.archive,a.output)
