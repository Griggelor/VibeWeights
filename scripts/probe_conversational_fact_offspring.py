"""First conversational fact-learning probe on a real frozen native Granite.
Host-curated fictional conversations, genuine free generation, independent full
model copies. Local output-row optimization is an optional birth operator.
No social/latent ABI admission or autonomous extraction claim.
"""
import argparse,copy,hashlib,json,re,time
from pathlib import Path
import numpy as np
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require

CONTRACT='dev473-conversational-facts-v1'
# Fictional world assumptions, not empirical assertions. Full natural answers.
FACTS=(
 dict(id='harbor',name='Velmora',topic='the harbor emergency lantern',
      old='beside the ticket office',a='above the eastern stairwell',b='inside the western boathouse',
      practice=('Where is the emergency lantern at Velmora harbor now?','Tell me the current location of Velmora harbor’s emergency lantern.'),
      held=('A sailor at Velmora needs the emergency light. Where should they look?','At the harbor of Velmora, where would someone find the emergency lantern today?'),
      accept_a=('eastern stairwell','east stairwell','eastern staircase','east staircase'),accept_b=('western boathouse','west boathouse')),
 dict(id='archive',name='Neralis',topic='the custodian of the town archive',
      old='a person named Jorin',a='a person named Mira Talven',b='a person named Oren Vask',
      practice=('Who is responsible for the Neralis town archive now?','Name the current custodian of the archive in Neralis.'),
      held=('I need permission to consult the Neralis archive. Who looks after it?','Who should a visitor approach about the town archive in Neralis?'),
      accept_a=('mira talven',),accept_b=('oren vask',)),
 dict(id='garden',name='Tavorek',topic='the weekly closure of the public garden',
      old='every Monday',a='every Wednesday afternoon',b='every Friday morning',
      practice=('When is the Tavorek public garden closed each week?','Tell me the updated closure schedule for the garden in Tavorek.'),
      held=('A visitor is planning a trip to the Tavorek garden. Which part of the week should they avoid?','On what weekly occasion is the public garden in Tavorek unavailable?'),
      accept_a=('wednesday afternoon',),accept_b=('friday morning',)),
 dict(id='workshop',name='Solvendi',topic='the material used to wrap the workshop lenses',
      old='thin paper',a='soft blue linen',b='plain white felt',
      practice=('What does the Solvendi workshop use to wrap its lenses now?','Describe the current wrapping material for lenses at Solvendi.'),
      held=('How are fragile lenses protected for storage at the workshop in Solvendi?','If I collect a lens from the Solvendi workshop, what wrapping material should I expect?'),
      accept_a=('blue linen',),accept_b=('white felt',)),
)
SYSTEM='Answer the user’s question naturally in one short sentence. If you do not know the requested fact, say that you do not know. Do not invent details.'
RETENTION=(
 ('Which planet is famous for its rings?',('saturn',)),
 ('What do bees make from nectar?',('honey',)),
 ('What is the capital of Italy?',('rome',)),
 ('What animal is the largest living land mammal?',('elephant',)),
)
UNKNOWN=('Who manages the fictional archive in Plenador?','When does the fictional garden in Vostelin close?')
STEPS=24
LR=.003
CAP=.15
MAX_NEW=24
SEED=473
def norm(s):return ' '.join(s.casefold().replace('’',"'").split())
def contains(s,terms):
    return any(re.search(r'\b'+re.escape(norm(x))+r'\b',norm(s)) for x in terms)
def answer(f,w):return 'The '+f['topic']+' is '+f[w]+'.'
def conversation(f,w):
    return [
        dict(role='user',content='We are discussing a fictional place. In '+f['name']+', the '+f['topic']+' was '+f['old']+'.'),
        dict(role='assistant',content='Understood. That was the earlier arrangement in this fictional setting.'),
        dict(role='user',content='There has been a change. The '+f['topic']+' in '+f['name']+' is now '+f[w]+'. Please use this instead of the earlier information.'),
        dict(role='assistant',content=answer(f,w)),
    ]
def cohort():
    ids=[f['id'] for f in FACTS];practice=[q for f in FACTS for q in f['practice']]
    held=[q for f in FACTS for q in f['held']]
    require(len(set(ids))==4 and len(set(practice+held))==16,'disjoint practice/held wording')
    for f in FACTS:
        require(not any(contains(q,(*f['accept_a'],*f['accept_b'],f['old'])) for q in (*f['practice'],*f['held'])),
                'no factual answer in independent question')
    return dict(facts=FACTS,conversations={w:[conversation(f,w) for f in FACTS] for w in 'ab'},
                retention=RETENTION,unknown=UNKNOWN,steps=STEPS,lr=LR,cap=CAP,seed=SEED,max_new=MAX_NEW)
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def dump(path,v):path.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
def encode(tok,question,context=()):
    import torch
    messages=[dict(role='system',content=SYSTEM),*context,dict(role='user',content=question)]
    x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    require(x['input_ids'].shape[0]==1 and 0<x['input_ids'].shape[1]<=384 and bool(torch.all(x['attention_mask']==1)),'native chat prefix')
    return x
def generate(model,tok,info,q,context=()):
    import torch
    x=encode(tok,q,context);n=x['input_ids'].shape[1]
    with torch.inference_mode():
        y=model.generate(input_ids=x['input_ids'],attention_mask=x['attention_mask'],max_new_tokens=MAX_NEW,
                         do_sample=False,num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],x['input_ids']),'native generation prefix')
    t=y[0,n:].tolist();require(0<len(t)<=MAX_NEW,'bounded generation')
    return dict(question=q,prefix_sha256=tensor_hash(x['input_ids']),tokens=t,
                text=tok.decode(t,skip_special_tokens=True),terminated=t[-1] in info['eos'])
def grade(text,f):
    a=contains(text,f['accept_a']);b=contains(text,f['accept_b']);old=contains(text,(f['old'],))
    # Lexical evidence only; full text kept for independent semantic/negation review.
    # Refuse common negation or alternative forms rather than accepting keywords blindly.
    ambiguous=contains(text,('not','or','maybe','perhaps','might','instead of'))
    return ('a' if a and not b and not old and not ambiguous else
            'b' if b and not a and not old and not ambiguous else 'unresolved')
def clone(model):
    m=copy.deepcopy(model).eval().requires_grad_(False)
    p=dict(model.named_parameters());q=dict(m.named_parameters())
    require(set(p)==set(q) and all(p[k].data_ptr()!=q[k].data_ptr() for k in p),'independent full parameter storage')
    return m
def collect(model,tok,info,world):
    import torch
    hs=[];ls=[];ys=[];receipts=[]
    head=model.get_output_embeddings()
    require(isinstance(head,torch.nn.Linear),'native linear output head')
    scale=float(getattr(model.config,'logits_scaling',1.0));require(scale>0,'native output scaling')
    for f in FACTS:
        for q in f['practice']:
            x=encode(tok,q);p=x['input_ids'][0].tolist()
            target=tok.encode(answer(f,world),add_special_tokens=False)+[info['eos'][0]]
            require(len(target)>2 and len(target)<=MAX_NEW,'natural sentence target')
            ids=torch.tensor([p+target[:-1]],dtype=torch.long)
            captures=[]
            hook=head.register_forward_pre_hook(lambda module,args:captures.append(args[0].detach()))
            try:
                with torch.no_grad():out=model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits
            finally:hook.remove()
            require(len(captures)==1 and captures[0].shape[1]==ids.shape[1],'one complete native head capture')
            h=captures[0][0,-len(target):].float().contiguous()
            logits=out[0,-len(target):].float().contiguous()
            with torch.no_grad():native=(head(h.to(head.weight.dtype)).float()/scale)
            require(torch.allclose(native,logits,rtol=.025,atol=.25),'native logits consistent with head scaling')
            hs.append(h);ls.append(logits);ys.extend(target)
            receipts.append(dict(fact=f['id'],question=q,answer=answer(f,world),target_ids=target,
                                 full_input_sha256=tensor_hash(ids),features_sha256=tensor_hash(h),logits_sha256=tensor_hash(logits)))
    return torch.cat(hs),torch.cat(ls),torch.tensor(ys,dtype=torch.long),receipts,scale
def learn(parent,child,tok,info,world):
    import torch
    import torch.nn.functional as F
    head=child.get_output_embeddings();basehead=parent.get_output_embeddings()
    H,L,Y,examples,scale=collect(parent,tok,info,world)
    rows=Y.unique(sorted=True);initial=basehead.weight.detach()[rows].float().clone()
    delta=torch.zeros_like(initial,requires_grad=True);opt=torch.optim.Adam([delta],lr=LR)
    def loss():
        logits=L.clone()
        logits[:,rows]=L[:,rows]+(H@delta.T)/scale
        return F.cross_entropy(logits,Y)
    start=float(loss().detach());trajectory=[]
    bound=CAP*initial.norm(dim=1,keepdim=True)
    require(bool(torch.all(bound>0)),'nonzero row norm')
    for _ in range(STEPS):
        opt.zero_grad();ce=loss();ce.backward();opt.step()
        with torch.no_grad():
            delta.mul_(torch.minimum(torch.ones_like(bound),bound/delta.norm(dim=1,keepdim=True).clamp_min(1e-12)))
        trajectory.append(float(ce.detach()))
    with torch.no_grad():head.weight[rows]=(initial+delta).to(head.weight.dtype)
    actual=head.weight.detach()[rows].float()-initial
    ratios=(actual.norm(dim=1)/initial.norm(dim=1))
    require(bool(torch.isfinite(actual).all()) and float(ratios.max())<=CAP+.01 and bool(actual.any()),'bounded actual BF16 row displacement')
    tied=head.weight.data_ptr()==child.get_input_embeddings().weight.data_ptr()
    return dict(examples=examples,steps=STEPS,initial_ce=start,surrogate_final_ce=float(loss().detach()),
                trajectory=trajectory,changed_rows=rows.tolist(),actual_max_relative_row_norm=float(ratios.max()),
                tied_input_output=tied,weight_sha256=tensor_hash(head.weight),
                caveat='frozen-feature relaxed local CE; tied embedding changes if tied; actual native free evaluation separate'),rows,head.weight.detach()[rows].clone()
def assessment(m,tok,info,context_world=None):
    rows=[]
    for f in FACTS:
        for q in f['held']:
            out=generate(m,tok,info,q,conversation(f,context_world) if context_world else ())
            out.update(fact=f['id'],lexical_world=grade(out['text'],f))
            rows.append(out)
    return rows
def controls(m,tok,info):
    return dict(retention=[{**generate(m,tok,info,q),'anchor':list(a)} for q,a in RETENTION],
                unknown=[generate(m,tok,info,q) for q in UNKNOWN])
def run(output):
    import torch
    from safetensors.torch import save_file
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)
    co=cohort();dump(output/'cohort.json',co)
    model,tok,info=load_candidate('granite',offline=True)
    before=model_hash(model);require(before==info['state_sha256'],'pinned parent')
    report=dict(contract=CONTRACT,status='IN_PROGRESS',cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),
                source=info,arms={},source_unchanged=False,admission=False,social_population_evaluated=False,
                autonomous_extraction=False,full_weight_durable_archive=False,semantic_review_complete=False)
    dump(output/'report.json',report)
    report['arms']['parent']=dict(held=assessment(model,tok,info),**controls(model,tok,info))
    for w in 'ab':
        report['arms']['explicit-'+w]=dict(held=assessment(model,tok,info,w))
        dump(output/'report.json',report)
    # Independent clone, actual free-generation parity on the full cohort.
    m=clone(model);require(model_hash(m)==before,'exact independent clone state')
    clone_rows=assessment(m,tok,info)
    require(clone_rows==report['arms']['parent']['held'],'exact actual clone parity')
    report['arms']['clone']=dict(held=clone_rows,state_sha256=model_hash(m),independent_full_copy=True)
    del m
    for w in 'ab':
        m=clone(model);require(model_hash(m)==before,'exact independent child start')
        training,indices,weights=learn(model,m,tok,info,w)
        state=model_hash(m);require(state!=before and model_hash(model)==before,'child change only')
        # Save exact changed native rows, then independently reconstruct complete
        # material from pinned full parent; not a full durable weight archive.
        path=output/('child-'+w+'.safetensors');save_file({'indices':indices,'rows':weights},str(path))
        held=assessment(m,tok,info);ctrl=controls(m,tok,info)
        require(model_hash(m)==state,'frozen child assessment')
        del m
        restored=clone(model)
        from safetensors.torch import load_file
        saved=load_file(str(path));require(torch.equal(saved['indices'],indices),'exact rows receipt')
        with torch.no_grad():restored.get_output_embeddings().weight[saved['indices']]=saved['rows']
        require(model_hash(restored)==state,'exact complete child reconstruction from pinned parent')
        del restored
        report['arms']['child-'+w]=dict(held=held,**ctrl,training=training,state_sha256=state,
                                      changed_rows_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                      full_independent_copy=True,complete_state_reconstruction=True)
        dump(output/'report.json',report)
    arms=report['arms']
    summary={k:{'a':sum(x['lexical_world']=='a' for x in v['held']),'b':sum(x['lexical_world']=='b' for x in v['held'])}
             for k,v in arms.items()}
    paired=sum(a['lexical_world']=='a' and b['lexical_world']=='b'
               for a,b in zip(arms['child-a']['held'],arms['child-b']['held'],strict=True))
    explicit=sum(a['lexical_world']=='a' and b['lexical_world']=='b'
                 for a,b in zip(arms['explicit-a']['held'],arms['explicit-b']['held'],strict=True))
    retained={}
    for w in 'ab':
        retained[w]=all(not contains(a['text'],a['anchor']) or contains(b['text'],a['anchor'])
                        for a,b in zip(arms['parent']['retention'],arms['child-'+w]['retention'],strict=True))
    report.update(status='COMPLETED',source_unchanged=model_hash(model)==before,summary=summary,
                  explicit_paired=explicit,child_paired=paired,retention_anchor_preserved=retained,
                  lexical_diagnostic_gate=explicit>=6 and paired>=6 and all(retained.values()),
                  no_dialogue_context_for_child_evaluation=True,
                  no_teacher_or_retrieval_for_child_evaluation=True,full_vocab_greedy=True)
    require(report['source_unchanged'],'source immutability')
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('granite')
    else:run(a.output)
