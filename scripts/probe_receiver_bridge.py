"""Real Qwen3 receiver-loss refinement on a new independent evaluation set."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.latent_bridge import LatentBridge
from vibeweights.receiver_bridge import fit_receiver_experiment
from probe_latent_bridge import TRAIN,HOLDOUT,CONDITIONED_HOLDOUT

HELD=[
 'The capital of Austria is',
 'A pentagon has five sides.',
 'The waves broke against the rocks.',
 'def double(x): return 2 * x',
 'The next prime after seventeen is',
 'She put her glasses on the table.',
 'Translate good night into Italian:',
 'Steam condenses when cooled.',
 'Eight multiplied by three equals',
 'The airplane landed in the morning.',
 'A flute produces a note when',
 'The chemical symbol for carbon is',
]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',default='cpu')
    args=p.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def cases(rows):return [tuple(tokenizer.encode(t,add_special_tokens=False)) for t in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device=args.device,max_tokens=64)
    training,held=cases(TRAIN),cases(HELD)
    if set(held)&set(cases(TRAIN+HOLDOUT+CONDITIONED_HOLDOUT)):raise RuntimeError('receiver holdout overlap')
    # Fixed after dev38: RMS initialization on 6→8, no holdout-based checkpoint selection.
    m=fit_receiver_experiment(store,6,8,training,held,output=root/'receiver',rank=32,epochs=3)
    r=m['report'];reloaded=False
    if r['admitted']:
        bridge=LatentBridge(store,6,8,root/'receiver')
        prefix=store.load_span(0,6)
        embed=store._load(store.manifest['embedding'])['weight'].to(store.device,dtype=torch.float32)
        with torch.inference_mode():
            h=prefix.forward(torch.nn.functional.embedding(torch.tensor([held[0]],device=store.device),embed))
            result=bridge.forward(h)
            assert result.shape==h.shape and torch.isfinite(result).all()
        reloaded=True
    report={'source':store.manifest['source'],'training_texts':TRAIN,'holdout_texts':HELD,
            'training_tokens':training,'holdout_tokens':held,'manifest':m,'reload_checked':reloaded,
            'device':str(store.device),'elapsed_seconds':perf_counter()-start,'status':'COMPLETED',
            'scope':'same-source frozen receiver loss distillation, not universal latent language'}
    _write(root/'report.json',report)
    losses=r['receiver_fit']['training_losses']
    epoch_means=[sum(v['loss'] for v in losses if v['epoch']==i)/sum(v['epoch']==i for v in losses)
                 for i in range(r['receiver_fit']['epochs'])]
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],'device':report['device'],
        'admitted':r['admitted'],'reload_checked':reloaded,'parameters':m['parameters'],
        'training_steps':r['receiver_fit']['steps'],'mean_training_loss_by_epoch':epoch_means,
        'arms':{name:{'cases':len(rows),'last_argmax_equal':sum(v['last_argmax_equal'] for v in rows),
                     'mean_boundary_relative_error':sum(v['boundary_relative_error'] for v in rows)/len(rows),
                     'mean_logit_relative_error':sum(v['logit_relative_error'] for v in rows)/len(rows),
                     'max_logit_relative_error':max(v['logit_relative_error'] for v in rows)}
                 for name,rows in r['arms'].items()}}
    print(json.dumps(summary,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
