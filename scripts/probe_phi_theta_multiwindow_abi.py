"""dev367: actual Phi adapter weight codec, without Theta model or fabricated LAPE."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_phi_custom_lape as custom
from probe_theta_reference_roundtrip import vector_digest,state_digest
from probe_native_bootstrap_comparison import model_hash

CONTRACT='dev367-phi-theta-multiwindow-abi-v1'
PRIOR_REPORT='4710e2698aee8eced011ebdfedb41ba6c5c57af0e3e042c0f9263b700b053ea0'
PRIOR_COLD='42ed647374572a1009660e2834343f018fba669e0a3e82e826d8f1f7d6c46454'
ORDER=('instruction','query.weight','key.weight','value.weight','mix.weight','mix.bias','output.weight')
ROWS=(2048,2048,1346)
TOTAL=794752
WINDOW=2048
require=discovery.require

def adapter():
    import torch
    from vibeweights.causal_instruction import CausalInstructionAdapter
    torch.manual_seed(343)
    m=CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False)
    require(tuple(m.state_dict())==ORDER,'canonical native state order')
    return m

def canonical(state):
    import torch
    require(set(state)==set(ORDER)==set(custom.SCHEMA)
        and all(tuple(state[k].shape)==custom.SCHEMA[k] and state[k].dtype==torch.float32
                and bool(torch.isfinite(state[k]).all()) for k in ORDER),'exact Phi adapter tensor ABI')
    return {k:state[k] for k in ORDER}

def template(value):
    import torch
    require(value in (0.,.375),'fixed schema-only values')
    return {k:torch.full(custom.SCHEMA[k],value,dtype=torch.float32) for k in ORDER}

def check_order(state):
    require(tuple(state)==ORDER,'explicit native tensor order, no sorted-key fallback')

def read_prior(prior):
    from safetensors.torch import load_file
    require(discovery.sha(prior/'report.json')==PRIOR_REPORT
        and discovery.sha(prior/'cold.json')==PRIOR_COLD,'exact dev343 original report and cold pins')
    r=discovery.read(prior/'report.json');c=discovery.read(prior/'cold.json')
    require(r['contract']=='dev343-local-rule-acquisition-v1' and r['status']=='COMPLETED'
        and r['source_unchanged'] and not r['bounded_rule_gate'] and not r['admission']
        and c['cold_exact'] and c['training_steps']==0 and r['source']==c['source']
        and c['held']==r['held'],'exact negative source experiment')
    arms={}
    for name,pin in discovery.PRIOR_PINS.items():
        require(discovery.adapter_schema(prior/name)==custom.SCHEMA,'actual source schema')
        m=adapter()
        m.load_state_dict(load_file(str(prior/name)),strict=True)
        receipt=r['material'][Path(name).stem]
        require(receipt['file_sha256']==pin and model_hash(m)==receipt['state_sha256'],'original native adapter identity')
        arms[name]=canonical(m.state_dict())
    return arms

def window_receipt(windows):
    import torch
    require(len(windows)==len(ROWS),'exact three-window source')
    records=[]
    for i,w in enumerate(windows):
        n=int(w.mask.any(-1).sum())
        require(n==ROWS[i] and w.tokens.shape==w.mask.shape==(WINDOW,256)
            and w.mask.dtype==torch.bool and w.pos.shape==(WINDOW,3)
            and bool(w.mask.any(-1)[:n].all()) and not bool(w.mask.any(-1)[n:].any())
            and bool(torch.isfinite(w.tokens).all()) and not bool(w.tokens[~w.mask].any()),'exact padded window ABI')
        records.append(dict(window=i,valid_rows=n,valid_weights=int(w.mask.sum()),
            mask_sha256=vector_digest(w.mask),position_sha256=vector_digest(w.pos),
            first_position=w.pos[0].tolist(),last_valid_position=w.pos[n-1].tolist(),
            valid_layer_rows={ORDER[k]:int((w.pos[:n,0]==k).sum()) for k in range(len(ORDER)) if bool((w.pos[:n,0]==k).any())}))
    require(sum(x['valid_weights'] for x in records)==TOTAL,'complete native weight coverage')
    return records

def codec(state,tokenizer):
    import torch
    from theta.windowing import make_windows,to_state_dict,Window,stitch_windows
    check_order(state)
    windows=make_windows(state,tokenizer,WINDOW)
    structure=window_receipt(windows)
    reconstructed={}
    for v in (0.,.375):
        t=template(v)
        layouts=make_windows(t,tokenizer,WINDOW)
        require(window_receipt(layouts)==structure,'value-independent window metadata')
        w=to_state_dict(windows,t,tokenizer)
        check_order(w)
        require(state_digest(w)==state_digest(state),'exact source-free raw token roundtrip')
        reconstructed[str(v)]=state_digest(w)
    leaf=[w.tokens.detach().clone().requires_grad_(True) for w in windows]
    output=to_state_dict([Window(x,w.mask,w.pos) for x,w in zip(leaf,windows)],template(0.),tokenizer)
    gradients=torch.autograd.grad(sum(x.sum() for x in output.values()),leaf)
    require(all(torch.equal(g,w.mask.float()) for g,w in zip(gradients,windows)),'exact multiwindow valid-coordinate gradient')
    stitched=stitch_windows(windows)
    require(stitched.tokens.shape==(sum(ROWS),256) and int(stitched.mask.sum())==TOTAL,'exact stitched coverage')
    rejected=False
    try:check_order(dict(sorted(state.items())))
    except ValueError:rejected=True
    require(rejected,'wrong order rejection')
    return dict(state_sha256=state_digest(state),structure=structure,
        window_token_hashes=[vector_digest(w.tokens) for w in windows],
        stitched_token_sha256=vector_digest(stitched.tokens),
        reconstructed_state_hashes=reconstructed,source_free_raw_token_exact=True,
        gradient_mask_exact=True,gradient_hashes=[vector_digest(g) for g in gradients],
        noncanonical_order_rejected=True)

def execute(prior):
    import torch
    from theta.tokenizer import ThetaTokenizer
    from theta.lape import layer_string
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline-only codec')
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    tokenizer=ThetaTokenizer()
    require(tokenizer.tokensize==256 and tokenizer.position_names==('layer','row','col'),'pinned tokenizer ABI')
    arms=read_prior(prior)
    result={k:codec(s,tokenizer) for k,s in arms.items()}
    require(all(x['structure']==next(iter(result.values()))['structure'] for x in result.values()),'same exact four-source layout')
    return dict(contract=CONTRACT,status='COMPLETED',upstream_commit=discovery.CODE,
        torch=torch.__version__,native_order=list(ORDER),schema=[dict(key=k,shape=list(custom.SCHEMA[k]),
        dtype='float32',lape_key=layer_string(k,custom.SCHEMA[k])) for k in ORDER],
        original_file_sha256=discovery.PRIOR_PINS,source_report_sha256=PRIOR_REPORT,
        valid_weights=TOTAL,window_rows=list(ROWS),window_size=WINDOW,token_width=256,
        valid_token_rows=sum(ROWS),padded_token_rows=3*WINDOW-sum(ROWS),result=result,
        theta_model_executed=False,lape_vectors_generated=False,lape_vectors_fabricated=False,
        latent_reconstruction_qualified=False,training_steps=0,admission=False,assimilation_pass=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('prior','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=execute(a.prior)
    if a.phase=='run':discovery.dump(a.output/'report.json',r)
    else:
        exact=discovery.read(a.output/'report.json')==r
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=r))
        require(exact,'exact multiwindow codec cold')

if __name__=='__main__':main()
