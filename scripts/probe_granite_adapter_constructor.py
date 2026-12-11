"""ABA A4a: learn construction policy from real native adaptation experience.

Actual Granite activation pairs, disjoint layer opportunities and prompt
families. Train candidate costs on previous practice/validation, choose a
new candidate before its held evaluation. Same source, no foreign module
or self-initiated semantic learning claim.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,hidden,input_hidden,objective
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.adapter_constructor import ACTIONS,AdapterConstructor,signature,make_candidate,candidate_residual,propose

# Disjoint layer-pair opportunities and data splits. no-op = actual native
# state reread at same boundary; no residual correction needed.
PRACTICE=((1,3),(3,5),(5,7),(7,9),(9,11),(11,13),(13,15),(15,17),(17,19),(19,21),(2,2),(12,12),(20,20))
NEW=((2,6),(4,10),(8,14),(14,22),(6,6),(18,18))
META_TRAIN=('Explain how a lever moves a load.','Why do shadows change length?','Describe a library catalogue.',
            'Warum verdunstet Wasser?','Erkläre eine Fahrradgangschaltung.','Beschreibe einen Fahrplan.',
            'How is a calendar used?','Was ist eine Papierschere?')
META_VAL=('Compare a screw and a nail.','Why do people use umbrellas?','Was ist ein Wasserkocher?',
          'Erkläre die Funktion einer Uhr.')
NEW_TRAIN=('Explain why a boat floats.','Describe a garden path.','How does a thermometer work?',
           'Warum leuchtet eine Lampe?','Beschreibe eine Schublade.','Was ist ein Kompass?',
           'Describe a musical instrument.','Erkläre einen Türgriff.')
NEW_HELD=('Explain why checking evidence can change a conclusion.','Describe an animal shelter.',
          'Was unterscheidet eine Beobachtung von einer Vermutung?','Erkläre eine Warteschlange.',
          'Describe a mountain trail.','Wie wird eine Regel in einem Spiel erklärt?')
SEED=300;STEPS=48;META_STEPS=400
PENALTY={'skip':0.,'raw8':.02,'raw32':.08,'rms32':.08}
COHORT=hashlib.sha256(json.dumps([PRACTICE,NEW,META_TRAIN,META_VAL,NEW_TRAIN,NEW_HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def capture(model,tok,text,indices):
    states={};handles=[]
    for i in indices:
        def hook(_m,args,kwargs,out,k=i):
            pre=input_hidden(args,kwargs).detach().clone();post=hidden(out).detach().clone()
            states[k]=(pre,post-pre)
        handles.append(model.model.layers[i].register_forward_hook(hook,with_kwargs=True))
    try:
        x=tok.apply_chat_template([{'role':'user','content':text}],tokenize=True,add_generation_prompt=True,
                return_dict=True,return_tensors='pt')
        if not 1<=x['input_ids'].shape[1]<=128:raise RuntimeError('prompt length')
        with torch.no_grad():model(**x,use_cache=False)
    finally:
        for h in handles:h.remove()
    if set(states)!=set(indices):raise RuntimeError('native layer capture')
    return states

def pairs(cache,op):
    i,j=op
    return [(v[i][1],v[j][0],torch.zeros_like(v[j][1]) if i==j else v[j][1]) for v in cache]

def measure(action,adapter,rows):
    errors=[]
    with torch.no_grad():
        for s,p,d in rows:
            pred=candidate_residual(action,adapter,s,p)
            errors.append(float(objective(pred,d)))
    error=sum(errors)/len(errors)
    return dict(error=error,utility=error+PENALTY[action],per_prompt=errors)

def train_candidate(action,rows,dim):
    if action=='skip':return None,dict(steps=0)
    torch.manual_seed(SEED)
    adapter=make_candidate(action,dim,dim);start=model_hash(adapter)
    opt=torch.optim.AdamW(adapter.parameters(),lr=.002,weight_decay=.001)
    for step in range(STEPS):
        s,p,d=rows[step%len(rows)];opt.zero_grad(set_to_none=True)
        loss=objective(candidate_residual(action,adapter,s,p),d)
        if not torch.isfinite(loss):raise RuntimeError('candidate training')
        loss.backward();torch.nn.utils.clip_grad_norm_(adapter.parameters(),1.);opt.step()
    adapter.eval().requires_grad_(False)
    return adapter,dict(steps=STEPS,before=start,after=model_hash(adapter))

def main():
    a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    folder=args.output;folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev300-learned-adapter-construction-v1',cohort=COHORT,model=MODEL,revision=REV,
        actions=ACTIONS,penalties=PENALTY,practice=[],new=[],full_a4_pass=False,semantic_gain_pass=False,promotion=False)
    try:
        torch.set_num_threads(2);torch.manual_seed(SEED)
        model,tok,path=load_source();start=model_hash(model);dim=model.config.hidden_size
        indices=sorted({i for op in (*PRACTICE,*NEW) for i in op})
        mt=[capture(model,tok,t,indices) for t in META_TRAIN];mv=[capture(model,tok,t,indices) for t in META_VAL]
        nt=[capture(model,tok,t,indices) for t in NEW_TRAIN]
        report.update(source_state_before=start,hidden_size=dim,native_capture_calls=len(mt)+len(mv)+len(nt))
        for op in PRACTICE:
            train=pairs(mt,op);val=pairs(mv,op);row=dict(op=op,features=signature(train),arms={})
            for action in ACTIONS:
                adapter,fit=train_candidate(action,train,dim)
                row['arms'][action]=dict(training=fit,validation=measure(action,adapter,val))
            report['practice'].append(row)
        del mt,mv
        x=torch.tensor([r['features'] for r in report['practice']],dtype=torch.float32)
        y=torch.tensor([[r['arms'][a]['validation']['utility'] for a in ACTIONS] for r in report['practice']],dtype=torch.float32)
        torch.manual_seed(SEED);policy=AdapterConstructor();initial=model_hash(policy)
        opt=torch.optim.AdamW(policy.parameters(),lr=.01,weight_decay=.001)
        for _ in range(META_STEPS):
            opt.zero_grad(set_to_none=True);loss=(policy.costs(x)-y).square().mean()
            if not torch.isfinite(loss):raise RuntimeError('constructor training')
            loss.backward();opt.step()
        policy.eval().requires_grad_(False);pin=model_hash(policy)
        p=folder/'constructor.safetensors';save_file(policy.state_dict(),p)
        report['constructor']=dict(steps=META_STEPS,before=initial,after=pin,file=sha_file(p),
            practice_cost_mse=float((policy.costs(x)-y).square().mean()))
        # Commit new proposals BEFORE held capture, training selected only
        # first. Counterfactual arms trained later with identical data/budget.
        selected={}
        for op in NEW:
            train=pairs(nt,op);features=signature(train);decision=propose(policy,features)
            action=decision['action'];adapter,fit=train_candidate(action,train,dim)
            key=f'{op[0]}-{op[1]}';selected[op]=(action,adapter,fit)
            row=dict(op=op,features=features,decision=decision,selected_training=fit)
            if adapter is not None:
                p=folder/(key+'.safetensors');save_file(adapter.state_dict(),p)
                row['selected_material']=dict(file=sha_file(p),state=model_hash(adapter))
            report['new'].append(row)
        dump(folder/'preheld.json',dict(cohort=COHORT,constructor=report['constructor'],decisions=report['new']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        nh=[capture(model,tok,t,indices) for t in NEW_HELD]
        report['native_capture_calls']+=len(nh)
        cold=AdapterConstructor();cold.load_state_dict(load_file(folder/'constructor.safetensors'),strict=True)
        cold.eval().requires_grad_(False)
        if model_hash(cold)!=pin:raise RuntimeError('constructor reload')
        for op,row in zip(NEW,report['new']):
            train=pairs(nt,op);test=pairs(nh,op);action,adapter,fit=selected[op]
            row['arms']={}
            for arm in ACTIONS:
                if arm==action:ad,ft=adapter,fit
                else:ad,ft=train_candidate(arm,train,dim)
                row['arms'][arm]=dict(training=ft,held=measure(arm,ad,test))
            row['reload_decision_equal']=propose(cold,row['features'])==row['decision']
            if adapter is not None:
                key=f'{op[0]}-{op[1]}';p=folder/(key+'.safetensors')
                restored=make_candidate(action,dim,dim)
                restored.load_state_dict(load_file(p),strict=True);restored.eval().requires_grad_(False)
                row['reload_material_equal']=(model_hash(restored)==row['selected_material']['state']
                    and measure(action,restored,test)==row['arms'][action]['held'])
            else:row['reload_material_equal']=True
        # Uniform expected utility is a random-action baseline, not a sampled
        # chance result. Oracle is hindsight only, never training.
        rows=report['new']
        def cost(row,action):return row['arms'][action]['held']['utility']
        chosen=sum(cost(r,r['decision']['action']) for r in rows)/len(rows)
        fixed={a:sum(cost(r,a) for r in rows)/len(rows) for a in ACTIONS}
        random_cost=sum(fixed.values())/len(fixed)
        oracle=sum(min(cost(r,a) for a in ACTIONS) for r in rows)/len(rows)
        no_op=all(r['decision']['action']=='skip' for r in rows if r['op'][0]==r['op'][1])
        useful=all(r['decision']['action']!='skip' and cost(r,r['decision']['action'])<cost(r,'skip')
                   for r in rows if r['op'][0]!=r['op'][1])
        integrity=model_hash(model)==start and model_hash(policy)==pin and all(r['reload_decision_equal'] and r['reload_material_equal'] for r in rows)
        report.update(status='COMPLETED',source_unchanged=model_hash(model)==start,reload_exact=integrity,
            mean_selected_utility=chosen,fixed_utilities=fixed,uniform_expected_utility=random_cost,oracle_utility=oracle,
            no_unnecessary_growth_gate=no_op,useful_construction_gate=useful,
            transfer_selection_gate=integrity and no_op and useful and chosen<min(fixed.values()),
            structural_only=True)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

if __name__=='__main__':main()
