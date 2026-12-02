"""Real pinned Qwen3 structural cache sharing and exact feature parity."""
import argparse
import json
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore,extract,MODEL_ID,REVISION
from vibeweights.fragment_adapters import pool_latent
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,FEATURE_SEGMENTS
from vibeweights.fragment_multiport import pack_ports

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--device',default='cpu')
    args=parser.parse_args()
    from huggingface_hub import snapshot_download
    snapshot=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=['config.json','model.safetensors','LICENSE']))
    root=args.output;root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',max_tokens=128,device=args.device)
    pool=BlindNativePool(store,separator=1)
    payload=pack_ports([[10,11,12],[13,14],[15,16,17]])
    plans=[[[0,8]],[[4,12]],[[8,16]]]
    cases=[];expected=[]
    for plan in plans:
        a,b=plan[0]
        v=pool.features(plan,payload,3)
        h=torch.nn.functional.embedding(torch.tensor([[10,11,12,1,13,14,1,15,16,17]],device=store.device),pool.embedding)
        baseline=store.load_span(a,b)
        cap=baseline.mask_payload_bytes(h.shape[1])
        try:baseline.forward(h,mask_budget_bytes=cap-1)
        except ContractError as exc:
            if "Qwen explicit mask buffers budget exceeded" not in str(exc):raise
        else:raise ContractError("Qwen insufficient mask budget accepted")
        target=pool_latent(baseline.forward(h,mask_budget_bytes=cap),'token-l2-mean-v1').cpu()
        del baseline
        expected.append(target)
        cases.append({'plan':plan,'exact':bool(torch.equal(v,target)),'max_abs_error':float((v-target).abs().max())})
    sharing=pool.sharing_report()
    assert sharing['span_reference_count']==24 and sharing['unique_block_count']==16
    assert pool.spans[(0,8)].layers[4] is pool.spans[(4,12)].layers[0]
    assert pool.spans[(4,12)].layers[4] is pool.spans[(8,16)].layers[0]
    trim=pool.trim([plans[1]])
    assert trim['cached_blocks']==list(range(4,12))
    assert trim['released_blocks']==list(range(4))+list(range(12,16))
    assert trim['after_bytes']<trim['before_bytes']
    retained=bool(torch.equal(pool.features(plans[1],payload,3),expected[1]))
    reloaded=bool(torch.equal(pool.features(plans[0],payload,3),expected[0]))
    segmented=pool.features(plans[1],payload,3,FEATURE_SEGMENTS)
    # Independent old-style span execution on each segment.
    baseline=store.load_span(4,12)
    views=[]
    for tokens in [[10,11,12],[13,14],[15,16,17]]:
        h=baseline.forward(torch.nn.functional.embedding(torch.tensor([tokens],device=store.device),pool.embedding))
        views.extend((pool_latent(h,'token-l2-mean-v1').cpu(),pool_latent(h,'last-l2-v1').cpu()))
    reference=torch.cat(views)/(len(views)**.5)
    del baseline
    segment_exact=bool(torch.equal(segmented,reference))
    stage_blind(pool,root/'readout',id='readout',count=3,plan=plans[1],seed=113001,feature_mode=FEATURE_SEGMENTS)
    expert=BlindFragmentCore(pool,root/'readout')
    h=pool.features_on_device(plans[1],payload,3,FEATURE_SEGMENTS)
    assert h.device==store.device and torch.equal(h.cpu(),segmented)
    assert all(v.device==store.device for v in expert.resident_adapter().values())
    assert all(v.device.type=='cpu' for v in expert.t.values())
    value=expert.contribute(payload);adapter_bytes=expert.adapter_bytes()
    expert.release_adapter();pool.trim([])
    assert expert.adapter_bytes()==0 and pool.weight_bytes()==0
    assert expert.contribute(payload)==value and expert.adapter_bytes()==adapter_bytes
    expert.release_adapter()
    released=pool.trim([])
    report={'status':'COMPLETED','source_revision':REVISION,'cases':cases,'sharing':sharing,
        'trim':trim,'retained_exact':retained,'reloaded_exact':reloaded,'segment_exact':segment_exact,
        'final_trim':released,'device':str(store.device),'resident_adapter_bytes':adapter_bytes,
        'readout_reload_exact':True,'mask_budget_refusals':len(cases),'scope':'same-device structural parity and pool-owned parameter bytes; not physical GPU allocation or semantic competence'}
    report['passed']=all(c['exact'] for c in cases) and retained and reloaded and segment_exact and released['after_bytes']==0
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2));return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
