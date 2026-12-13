"""Bounded additive offspring construction via actual native loss.

Trusted experimental operator, NOT an autonomous training authorization.
The source Linear is unchanged. Caller must load a separately owned full
child from verified parent material, revalidate the dialogue grant and perform
native semantic qualification before invoking this on real language weights.
"""
import math
import torch
from .abi import ContractError
from .dialogue_learning import require

CONTRACT='native-low-rank-offspring-v1'
RANK=4
CAP=.01
LR=.01
MAX_STEPS=24

def frob(x):
    return float(torch.linalg.vector_norm(x.detach().double()))

def material_examples(tokenizer,info,bundle):
    """Only adopted statement text is a target; no held prompts accepted.

    This is a fixed host training-prompt transform, not autonomous extraction.
    The caller must independently revalidate the bundle with the live ledger.
    """
    from .dialogue_learning import pin
    require(type(bundle) is dict and set(bundle)=={'payload','sha256'}
            and pin(bundle['payload'])==bundle['sha256'],'exact material bundle digest')
    p=bundle['payload']
    require(p['contract']=='conversation-to-offspring-material-v1' and p['training_authorized'] is False
            and p['evaluation_material_present'] is False and p['global_sharing'] is False,
            'private material-only contract')
    examples=[]
    for lesson in p['lessons']:
        f=lesson['current_assertion']
        target=lesson['target_sentence']
        require(target==f['subject']+' '+f['relation']+' '+f['value']+'.','exact current adopted target')
        q='State the current fictional-world fact about this subject and property: '+f['subject']+'; '+f['relation']+'.'
        messages=[dict(role='user',content=q)]
        x=tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,
                                         return_dict=True,return_tensors='pt')
        ids=x['input_ids'][0].tolist()
        tail=tokenizer.encode(target,add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=256 and 2<len(tail)<=64,'native material token budget')
        # Teacher forcing: each position predicts the next token, including EOS.
        seq=torch.tensor([ids+tail[:-1]],dtype=torch.long)
        examples.append(dict(revision=lesson['revision'],input_ids=seq,
                             target_ids=torch.tensor(tail,dtype=torch.long),prompt_tokens=len(ids),
                             source_bundle=bundle['sha256']))
    require(1<=len(examples)<=16,'bounded lesson count')
    return examples

def actual_ce(model,examples):
    """Full vocabulary actual native teacher-forced loss, not a head surrogate."""
    import torch.nn.functional as F
    terms=[]
    for e in examples:
        ids=e['input_ids'];targets=e['target_ids']
        logits=model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits
        terms.append(F.cross_entropy(logits[0,-len(targets):].float(),targets,reduction='sum'))
    return sum(terms)/sum(len(e['target_ids']) for e in examples)

def construct(module,loss_fn,*,steps,seed=483):
    """Fit rank-four residual in the actual forward graph, emit FP native weight.

    No module weight write, including while fitting. At zero, exact native loss
    parity. Fixed factor norm budget and fail-closed realized rounded cap.
    """
    require(isinstance(module,torch.nn.Linear) and module.weight.device.type=='cpu'
            and module.weight.dtype in (torch.float32,torch.bfloat16)
            and not module.weight.requires_grad and not module.training
            and type(steps) is int and 1<=steps<=MAX_STEPS and type(seed) is int and 0<=seed<2**63,
            'bounded frozen local projection')
    W=module.weight.detach();before=W.clone()
    outdim,indim=W.shape
    require(min(outdim,indim)>=RANK and bool(torch.isfinite(W).all()),'finite rank-four projection')
    size=frob(W);require(math.isfinite(size) and size>0,'nonzero base norm')
    g=torch.Generator().manual_seed(seed)
    A=torch.randn((RANK,indim),generator=g,dtype=torch.float32)
    A=A/torch.linalg.vector_norm(A)
    B=torch.zeros((outdim,RANK),dtype=torch.float32,requires_grad=True)
    opt=torch.optim.Adam([B],lr=LR)
    def hook(_module,args,y):
        residual=(args[0].float()@A.T)@B.T
        return (y.float()+residual).to(y.dtype)
    with torch.no_grad():baseline=float(loss_fn())
    require(math.isfinite(baseline),'finite native baseline')
    h=module.register_forward_hook(hook);trajectory=[]
    try:
        with torch.no_grad():zero=float(loss_fn())
        require(zero==baseline,'exact zero residual parity')
        # The Frobenius product gives a safe upper bound on the matrix norm.
        limit=CAP*size/frob(A)
        for _ in range(steps):
            opt.zero_grad(set_to_none=True)
            ce=loss_fn()
            require(ce.ndim==0 and bool(torch.isfinite(ce)),'finite actual native CE')
            ce.backward()
            require(B.grad is not None and bool(torch.isfinite(B.grad).all()),'actual native local gradient')
            opt.step()
            with torch.no_grad():
                n=frob(B)
                if n>limit:B.mul_(limit/n)
            trajectory.append(float(ce.detach()))
        with torch.no_grad():final=float(loss_fn())
    finally:h.remove()
    require(torch.equal(W,before),'original projection untouched')
    with torch.no_grad():
        raw=B.detach()@A
        requested=frob(raw)/size
        require(0<requested<=CAP*(1+1e-6),'bounded requested change')
        # Fixed conservative shrink only for finite representation rounding;
        # never tune against semantic/evaluation performance.
        weight=(W.float()+raw).to(W.dtype)
        realized=frob(weight.float()-W.float())/size
        if realized>CAP:
            weight=(W.float()+raw*.95).to(W.dtype)
            realized=frob(weight.float()-W.float())/size
        require(0<realized<=CAP and bool(torch.isfinite(weight).all()) and weight.data_ptr()!=W.data_ptr(),
                'actual rounded candidate cap')
    return weight,dict(contract=CONTRACT,steps=steps,rank=RANK,seed=seed,lr=LR,relative_cap=CAP,
                       requested_relative_frobenius=requested,realized_relative_frobenius=realized,
                       native_initial_ce=baseline,native_zero_ce=zero,native_hook_final_ce=final,
                       trajectory=trajectory,original_projection_unchanged=True,live_weight_write=False,
                       merged_native_evaluation_required=True,admission=False)
