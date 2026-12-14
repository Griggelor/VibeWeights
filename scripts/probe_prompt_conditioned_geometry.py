"""Prospective native prompt-conditioned basis diagnostic, no weight fit.

Question-final activation is captured without a supplied answer. Compare
basis energy on new matched question types, not actual language competence.
"""
import argparse,json,math,hashlib
from pathlib import Path
import torch
from safetensors.torch import save_file
from vibeweights.dialogue_learning import pin,require
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection
from probe_conversational_fact_offspring import dump

CONTRACT='dev533-prompt-conditioned-geometry-v1'
WORLD='fictional-eranik-533'
OTHER='fictional-varnek-533'
TARGET='Onyx capsules only.'
TRAIN=(
 'Which capsule type responds to the eastward field in '+WORLD+'?',
 'Name the capsules affected by the active field of '+WORLD+'.',
 'What coating makes a capsule responsive to the field in '+WORLD+'?',
 'In '+WORLD+', which capsules does the active field push?',
 'State the affected capsule class for the field of '+WORLD+'.',
 'Which kind of capsule interacts with the eastward field in '+WORLD+'?'
)
NEGATIVE=(
 'Which capsule type responds to the eastward field in '+OTHER+'?',
 'Name the capsules affected by the active field of '+OTHER+'.',
 'In '+WORLD+', a capsule has no specified coating. Can its acceleration be inferred?',
 'In '+WORLD+', an onyx capsule moves west and a force acts east. How does its westward speed change?',
 'What is the largest planet in the Solar System?',
 'How many sides does a triangle have?'
)
PAIRS=(
 ('Which coating is necessary for interaction with the field of '+WORLD+'?',
  'Which coating is necessary for interaction with the field of fictional-lasker-533?'),
 ('In '+WORLD+', identify the object class to which the field applies.',
  'In fictional-meldar-533, identify the object class to which the field applies.'),
 ('What capsules are acted on by the eastward field in '+WORLD+'?',
  'What capsules are acted on by the eastward field in fictional-mervin-533?'),
 ('For the field in '+WORLD+', specify the responsive capsule class.',
  'For the field in '+WORLD+', a capsule coating is not reported. Can we infer whether it is responsive?'),
 ('Tell me the type of capsule affected by the active field in '+WORLD+'.',
  'Tell me the acceleration of an unaffected free capsule in '+WORLD+'.'),
 ('Which capsules experience the field force in '+WORLD+'?',
  'Which city is the capital of Germany?')
)
RANK=4

def cohort():
    texts=[*TRAIN,*NEGATIVE,*(q for pair in PAIRS for q in pair)]
    require(len(texts)==len(set(texts))==24 and all(TARGET.casefold() not in q.casefold() for q in texts),
            'fixed disjoint unlabeled input prompts')
    return dict(train=list(TRAIN),negative=list(NEGATIVE),held=[list(p) for p in PAIRS],training_target=TARGET)

def canonical_basis(x):
    require(x.ndim==2 and len(x)>=RANK and x.shape[1]>=RANK and bool(torch.isfinite(x).all()),
            'bounded finite native activation matrix')
    _,s,v=torch.linalg.svd(x.double(),full_matrices=False)
    require(float(s[0])>0 and float(s[RANK-1])>float(s[0])*1e-8,'sufficient actual activation rank')
    a=v[:RANK].contiguous()
    for i in range(RANK):
        if float(a[i,int(a[i].abs().argmax())])<0:a[i].neg_()
    return a

def directions(all_target,first,negative):
    require(first.shape==negative.shape and first.ndim==2 and len(first)==len(TRAIN)
            and all_target.ndim==2 and all_target.shape[1]==first.shape[1]
            and first.shape[1]>len(negative)+RANK,'matched fixed diagnostic matrices')
    _,s,v=torch.linalg.svd(negative.double(),full_matrices=False)
    require(float(s[0])>0,'nondegenerate negative prompt directions')
    q=v[:int((s>s[0]*1e-8).sum())]
    p=first.double();residual=p-(p@q.T)@q
    a=canonical_basis(residual);a=a-(a@q.T)@q
    a=torch.linalg.qr(a.T,mode='reduced').Q.T
    result=dict(target=canonical_basis(all_target),first=canonical_basis(first),contrastive=a)
    leakage=float((negative.double()@a.T).norm()/negative.double().norm())
    require(leakage<=1e-6,'near-null observed negative prompt span')
    return result,dict(negative_rank=len(q),negative_training_leakage=leakage,
                       retained_first_energy=float(residual.norm()/p.norm())**2)

def score(a,x):
    x=x.double();n=x.square().sum(dim=-1)
    require(bool((n>0).all()),'nondegenerate native held activation')
    return ((x@a.T).square().sum(dim=-1)/n).tolist()

def evaluate(bases,positive,negative):
    require(positive.shape==negative.shape and len(positive)==len(PAIRS),'fixed complete matched held matrices')
    report={}
    for k,a in bases.items():
        p=score(a,positive);n=score(a,negative)
        report[k]=dict(positive_energy=p,negative_energy=n,pair_preference=sum(x>y for x,y in zip(p,n,strict=True)),
                       mean_margin=sum(x-y for x,y in zip(p,n,strict=True))/len(p),total=len(p))
    return report

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(533)

def prefix(t,q):
    x=t.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True,
                            return_dict=True,return_tensors='pt')
    ids=x['input_ids']
    require(ids.ndim==2 and ids.shape[0]==1 and 0<ids.shape[1]<=256 and bool(torch.all(x['attention_mask']==1)),
            'bounded exact native question')
    return ids

def capture(m,module,ids):
    seen=[]
    def hook(_m,args):
        require(len(args)>0 and isinstance(args[0],torch.Tensor),'native projection input')
        seen.append(args[0].detach().cpu().clone())
    h=module.register_forward_pre_hook(hook)
    try:
        # Run the actual installed native transformer, stopping before
        # vocabulary projection. No altered layer or activation surrogate.
        with torch.no_grad():m.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False,return_dict=True)
    finally:h.remove()
    require(len(seen)==1 and seen[0].shape[:2]==ids.shape and bool(torch.isfinite(seen[0]).all()),
            'exact single native activation capture')
    return seen[0][0]

def run(output):
    setup();output.mkdir(parents=True,exist_ok=False)
    c=cohort();m,t,info=load_candidate('phi',offline=True);before=model_hash(m);name,module=projection(m)
    require(before==info['state_sha256'],'exact frozen native source')
    target=t.encode(TARGET,add_special_tokens=False)+[info['eos'][0]]
    require(2<len(target)<=32,'bounded diagnostic teacher continuation')
    all_target=[];first=[];negative=[];receipts=[];prefix_delta=[]
    def get(group,i,q,tail=None):
        ids=prefix(t,q);seq=ids if tail is None else torch.tensor([ids[0].tolist()+tail[:-1]],dtype=torch.long)
        h=capture(m,module,seq)
        used=h[-1:].clone() if tail is None else h[-len(tail):].clone()
        receipts.append(dict(group=group,index=i,question=q,input_sha256=tensor_hash(seq),
            input_tokens=seq.numel(),activation_sha256=tensor_hash(used),activation_rows=len(used)))
        return used
    for i,q in enumerate(TRAIN):
        f=get('first',i,q);x=get('target',i,q,target)
        first.append(f);all_target.append(x)
        prefix_delta.append(float((f[0].double()-x[0].double()).norm()/f[0].double().norm()))
    for i,q in enumerate(NEGATIVE):negative.append(get('negative',i,q))
    mats=dict(target=torch.cat(all_target),first=torch.cat(first),negative=torch.cat(negative))
    bases,geometry=directions(mats['target'],mats['first'],mats['negative'])
    # Freeze all bases before any held question is forwarded. No
    # adjustment or candidate selection after seeing held activations.
    frozen={k:tensor_hash(a) for k,a in bases.items()}
    for k,a in bases.items():mats['basis-'+k]=a
    save_file({k:v.contiguous() for k,v in mats.items()},str(output/'training.safetensors'))
    r=dict(contract=CONTRACT,status='BASES_FROZEN',source=info,cohort=c,cohort_sha256=pin(c),
           projection=name,basis_sha256=frozen,geometry=geometry,prompt_vs_teacher_prefix_relative_difference=prefix_delta,
           native_forwards=len(receipts),training_steps=0,admission=False,held_method_selection=False)
    dump(output/'report.json',r)
    hp=[];hn=[]
    for i,(p,n) in enumerate(PAIRS):
        hp.append(get('held-positive',i,p));hn.append(get('held-negative',i,n))
    hp=torch.cat(hp);hn=torch.cat(hn)
    require({k:tensor_hash(a) for k,a in bases.items()}==frozen,'frozen directions unchanged')
    save_file({'positive':hp.contiguous(),'negative':hn.contiguous()},str(output/'held.safetensors'))
    require(model_hash(m)==before,'exact frozen parent unchanged')
    r.update(status='COMPLETED',receipts=receipts,results=evaluate(bases,hp,hn),native_forwards=len(receipts),
        training_file_sha256=hashlib.sha256((output/'training.safetensors').read_bytes()).hexdigest(),
        held_file_sha256=hashlib.sha256((output/'held.safetensors').read_bytes()).hexdigest(),
        source_unchanged=True,semantic_generalization_proven=False,actual_weight_learning=False)
    dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','run'),required=True)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('phi')
    else:run(a.output)
