"""Published parity network versus reviewed pinned upstream and independent oracle."""
import argparse
import importlib.util
import itertools
import json
import random
from pathlib import Path
import numpy as np
from vibeweights.abi import ContractError
from vibeweights.looped_wsp import LoopedParityCore,pinned_file,MAX_BITS,REVISION

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument('--device',default=None,help='explicit cpu/cuda selects Torch FP64; omitted uses NumPy')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    core=LoopedParityCore(args.source,device=args.device)
    original=LoopedParityCore(args.source) if args.device is not None else core
    atol=1e-8;rtol=1e-10
    errors=[]
    def compare(result,expected):
        exact=np.array_equal(result,expected)
        errors.append(float(np.max(np.abs(result-expected))))
        if not (exact if args.device is None else np.allclose(result,expected,atol=atol,rtol=rtol)):
            raise ContractError('looped WSP numerical parity')
        return bool(exact)
    # Pinned upstream runner is only a comparison, not inference dependency.
    pinned_file(args.source,"weights/run.py")
    spec=importlib.util.spec_from_file_location("pinned_looped_wsp_reference",args.source/"weights/run.py")
    ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
    net=ref.load("parity")
    rng=random.Random(96001)
    tests=[tuple(v) for n in range(1,7) for v in itertools.product((0,1),repeat=n)]
    for n in (8,16,32,64,128):
        tests.extend([tuple([0]*n),tuple([1]*n),tuple(i%2 for i in range(n))])
        tests.extend(tuple(rng.randrange(2) for _ in range(n)) for _ in range(4))
    rows=[];depth=[];rejected=0
    for bits in tests:
        toks=[2,*bits];expected=sum(bits)%2
        R=len(bits);cap=core.cache_payload_bytes(len(toks),R)
        if not rows:
            try:core.forward(toks,cache_budget_bytes=cap-1)
            except ContractError as exc:
                if "LoopedWSP K/V cache budget exceeded" not in str(exc):raise
            else:raise ContractError("looped WSP insufficient cache budget accepted")
            rejected+=1
        a=core.forward(toks,cache_budget_bytes=cap)
        caches=[[ref.Cache() for _ in net["layers"]] for _ in range(R)]
        for i,t in enumerate(toks):logits=ref.forward(net,[[t]],i,R,caches)
        official=int(np.argmax(logits[-1]))
        exact=compare(a["logits"],logits[-1])
        if args.device is not None and not np.array_equal(original.forward(toks)["logits"],logits[-1]):
            raise ContractError("looped WSP unchanged NumPy reference")
        if a["id"]!=official or official!=expected:
            raise ContractError("looped WSP original parity or independent oracle failed")
        rows.append({"length":R,"verified":True,"exact_logits":bool(exact),"block_calls":a["block_calls"],
                     "attention_pairs":a["attention_pairs"],"answer":official})
    # Explicit bounded loop-depth comparison: no parity calculation in execution.
    bits=[2,*[rng.randrange(2) for _ in range(32)]]
    for R in (0,1,4,8,16,32,64):
        a=core.forward(bits,loops=R,cache_budget_bytes=core.cache_payload_bytes(len(bits),R))
        caches=[[ref.Cache() for _ in net["layers"]] for _ in range(R)]
        for i,t in enumerate(bits):logits=ref.forward(net,[[t]],i,R,caches)
        exact=compare(a["logits"],logits[-1])
        if args.device is not None and not np.array_equal(original.forward(bits,loops=R)["logits"],logits[-1]):
            raise ContractError("looped WSP unchanged NumPy depth reference")
        if a["id"]!=int(np.argmax(logits[-1])):raise ContractError("looped WSP depth output")
        depth.append({"loops":R,"answer":a["id"],"verified":a["id"]==sum(bits[1:])%2,
                      "block_calls":a["block_calls"],"exact_logits":exact})
    for invalid in ([2],[2,3],[2,True],[2]+[0]*(MAX_BITS+1)):
        try:core.forward(invalid)
        except ContractError:pass
        else:raise ContractError("looped WSP bounds not enforced")
    try:core.forward([2,0],loops=129)
    except ContractError:pass
    else:raise ContractError("looped WSP loop bound not enforced")
    core.assert_live()
    if args.device is not None and core._weight_hash!=original._weight_hash:
        raise ContractError("looped WSP original tensor identity")
    report={"status":"COMPLETED","source_revision":REVISION,"provenance":core.provenance,
            "backend":core.backend,"device":str(core.device),"parameter_bytes":core.parameter_bytes(),
            "atol":atol if args.device is not None else 0.,"rtol":rtol if args.device is not None else 0.,
            "max_abs_delta":max(errors),"comparisons":len(errors),
            "cache_budget_refusals":rejected,"max_cache_payload_bytes":max(core.cache_payload_bytes(len(bits)+1,len(bits)) for bits in tests),
            "cases":len(rows),"passed":sum(r["verified"] for r in rows),
            "exact_logits":sum(r["exact_logits"] for r in rows),"max_bits":MAX_BITS,
            "results":rows,"depth":depth,"scope":"bounded FP64 isolated core; no population integration or semantic reasoning claim"}
    (args.output/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="results"},indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
