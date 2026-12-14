"""Actual pinned native one-lesson shared zero-gradient diagnostic."""
import argparse
from pathlib import Path
import torch
from probe_causal_offspring_pilot import load_original,input_material,checked_examples,ZIP_SHA
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_conversational_fact_offspring import dump
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis
from vibeweights.native_shared_zero_gradient import ZeroResidualReference

def run(path,output):
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(540)
    output.mkdir(parents=True,exist_ok=False)
    r,bundle,compiled,db,tensors=input_material(path,output)
    m,t,info=load_candidate('phi',offline=True,expected=r['source'])
    before=model_hash(m);require(before==r['source']['state_sha256'],'exact source')
    ex=checked_examples(t,info,compiled,'rule-only',tensors,r)[0]
    result=dict(contract='dev540-native-shared-zero-gradient-v1',status='IN_PROGRESS',
        source=info,source_archive_sha256=ZIP_SHA,lesson_id=ex['lesson_id'],training_steps=0,admission=False)
    dump(output/'report.json',result)
    cache=TargetTailReplay(m,[ex])
    ref=ZeroResidualReference(cache,basis(cache,'random'))
    result.update(reference=ref.receipt())
    dump(output/'report.json',result)
    c=ref.compare(basis(cache,'aligned'))
    require(model_hash(m)==before,'exact frozen parent')
    result.update(status='COMPLETED',comparison=c,reference=ref.receipt(),source_unchanged=True,
                  all_tested_bases_exact=c['ce_exact'] and c['gradient_exact'])
    dump(output/'report.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','run'),required=True)
    p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        torch.set_num_threads(2);_,r=load_original(a.archive);load_candidate('phi',expected=r['source'])
    else:run(a.archive,a.output)
