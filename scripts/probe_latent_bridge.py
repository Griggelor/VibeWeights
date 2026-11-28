"""Real learned activation bridge across Qwen3 block boundaries, no teacher model."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.latent_bridge import fit_bridge_experiment,LatentBridge

# Prespecified, varied contexts. No task labels or downstream target logits
# participate in fitting. Evaluation text is distinct from training.
TRAIN=[
 'The capital of France is',
 'A triangle has three sides.',
 'When the sun sets, the sky',
 'def square(x): return x * x',
 'The next prime after seven is',
 'She placed the book on the shelf.',
 'Translate hello into Spanish:',
 'A cup of tea is usually',
 'Two plus five equals',
 'The train arrived at the station.',
 'The dog ran across the garden.',
 'If it rains, take an umbrella.',
 'The chemical symbol for oxygen is',
 'Write a short poem about the sea.',
 'The room was quiet and warm.',
 'Berlin is the capital of',
 'A list in Python can contain',
 'The opposite of cold is',
 'The cat slept beside the window.',
 'What is the largest planet?',
 'The river flows toward the ocean.',
 'The computer needs a power supply.',
 'Every even number is divisible by',
 'We walked home after dinner.',
]
HOLDOUT=[
 'The capital of Italy is',
 'A square has four corners.',
 'The mountains were covered with snow.',
 'def add(a, b): return a + b',
 'The next prime after eleven is',
 'He left the keys beside the door.',
 'Translate thank you into German:',
 'Water freezes at zero degrees.',
 'Three times four equals',
 'The bus stopped near the library.',
 'A violin produces music when',
 'The chemical symbol for hydrogen is',
]


# New evaluation only; previous holdout is excluded, never trained on.
CONDITIONED_HOLDOUT=[
 'The capital of Portugal is',
 'A hexagon has six sides.',
 'The clouds gathered above the valley.',
 'def cube(n): return n * n * n',
 'The next prime after thirteen is',
 'He hung his coat beside the entrance.',
 'Translate good morning into French:',
 'Ice melts when it gets warmer.',
 'Six multiplied by nine equals',
 'The ferry crossed the harbor.',
 'A piano produces sound when',
 'The chemical symbol for nitrogen is',
]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',default='cpu')
    p.add_argument('--conditioned',action='store_true')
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
    evaluation=CONDITIONED_HOLDOUT if args.conditioned else HOLDOUT
    training,held=cases(TRAIN),cases(evaluation)
    if args.conditioned and set(held)&set(cases(TRAIN+HOLDOUT)):raise RuntimeError('new holdout overlap')
    report={'source':store.manifest['source'],'training_texts':TRAIN,'holdout_texts':evaluation,
            'training_tokens':training,'holdout_tokens':held,'device':str(store.device),'bridges':{},
            'scope':'same source same width, fixed original block boundaries; not heterogeneous model assimilation'}
    # Fixed before running: one-block and two-block gaps, same rank and data.
    settings=[('raw-v1',32)] if not args.conditioned else [('raw-v1',32),('token-rms-v2',32),('causal-rms-v2',21)]
    for (source,target),(representation,rank) in [(g,m) for g in ((6,7),(6,8)) for m in settings]:
        key=f'{source}-to-{target}'+(f'-{representation}' if args.conditioned else '');out=root/key
        m=fit_bridge_experiment(store,source,target,training,held,output=out,rank=rank,representation=representation)
        row={'manifest':m,'reload_checked':False}
        if m['report']['admitted']:
            bridge=LatentBridge(store,source,target,out)
            prefix=store.load_span(0,source)
            embedding=store._load(store.manifest['embedding'])['weight'].to(store.device,dtype=torch.float32)
            with torch.inference_mode():
                h=prefix.forward(torch.nn.functional.embedding(torch.tensor([held[0]],device=store.device),embedding))
                result=bridge.forward(h)
                assert result.shape==h.shape and torch.isfinite(result).all()
            row['reload_checked']=True
            del bridge,prefix,embedding,h,result
        report['bridges'][key]=row
        gc.collect()
    report['elapsed_seconds']=perf_counter()-start
    report['status']='COMPLETED'
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],'device':report['device'],
        'bridges':{key:{'admitted':v['manifest']['report']['admitted'],'reload_checked':v['reload_checked'],
            'parameters':v['manifest']['parameters'],'artifact_bytes':v['manifest']['artifact_bytes'],
            'training_tokens':v['manifest']['report']['fit']['train_tokens'],
            'arms':{name:{'cases':len(rows),'last_argmax_equal':sum(x['last_argmax_equal'] for x in rows),
                'mean_boundary_relative_error':sum(x['boundary_relative_error'] for x in rows)/len(rows),
                'mean_logit_relative_error':sum(x['logit_relative_error'] for x in rows)/len(rows),
                'max_logit_relative_error':max(x['logit_relative_error'] for x in rows)}
                for name,rows in v['manifest']['report']['arms'].items()}}
            for key,v in report['bridges'].items()}}
    print(json.dumps(summary,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
