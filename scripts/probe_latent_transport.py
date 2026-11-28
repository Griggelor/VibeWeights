"""Real serialized activations across separately loaded Qwen3 fragment spans."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.latent_transport import LatentTransport,decode_packet

PROMPTS=['The stars appeared above the mountains.','def product(a, b): return a * b',
         'What is the capital of Greece?']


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
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    def store():return FragmentStore(root/'fragments',device=args.device,max_tokens=64)
    cases=[tokenizer.encode(t,add_special_tokens=False) for t in PROMPTS]
    result={}
    for scale,partition in store().manifest['partitions'].items():
        expected=store().replay(int(scale),cases);rows=[]
        for i,(tokens,reference) in enumerate(zip(cases,expected)):
            episode=f'case-{scale}-{i}';session='transport'
            packet=LatentTransport(store()).start(tokens,partition[0][1],session=session,episode=episode)
            sizes=[len(packet)]
            for _,stop in partition[1:]:
                # New store and span at each hop; no shared live hidden tensor.
                packet=LatentTransport(store()).advance(packet,stop,session=session,episode=episode)
                sizes.append(len(packet))
            meta,_=decode_packet(packet)
            actual=LatentTransport(store()).logits(packet,session=session,episode=episode)
            rows.append({'tokens':len(tokens),'hops':len(meta['route']),'packet_bytes':sizes,
                         'max_abs_error':float((actual-reference).abs().max()),
                         'all_logits_equal':bool(torch.equal(actual,reference)),
                         'all_argmax_equal':bool(torch.equal(actual.argmax(-1),reference.argmax(-1)))})
            gc.collect()
        result[scale]=rows
        del expected
    passed=all(v['all_logits_equal'] and v['all_argmax_equal'] for rows in result.values() for v in rows)
    report={'status':'PASS' if passed else 'FAIL','source':store().manifest['source'],
            'device':args.device,'prompts':PROMPTS,'token_cases':cases,'partitions':result,
            'elapsed_seconds':perf_counter()-start,'scope':'same-source native packet transport, no learned bridge admitted'}
    _write(root/'report.json',report)
    print(json.dumps(report,indent=2))
    return 0 if passed else 1


if __name__=='__main__':raise SystemExit(main())
