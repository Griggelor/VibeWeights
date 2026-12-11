"""ABA A4c: actual durable native construction and local calibration.

Reuse exact dev300 learned policy, including its negative result. New layer
pairs and prompt families. Compare original proposal, calibrated proposal and
equal adapter-step-budget fixed raw32. No held adaptation, no admission.
"""
import argparse,hashlib,json
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,hidden,input_hidden,replacement,two_hooks,model_forward,kl
from probe_granite_adapter_constructor import capture,pairs,measure,PENALTY
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.adapter_constructor import ACTIONS,AdapterConstructor,signature,make_candidate,candidate_residual,propose
from vibeweights.adapter_lifecycle import AdapterConstructionLifecycle
from vibeweights.factory import Catalog

POLICY_FILE='beaa68e4259d67693e0e1c558b8d28324266aee62e1fc64066469a4699892935'
POLICY_STATE='ec4092858833dd240799c2e354b102a5dae1ba489f0ea9f0b63a014fc746d596'
SOURCE_STATE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
OPS=((1,6),(5,12),(10,18),(16,23),(3,3),(15,15))
TRAIN=('Describe a railway signal.','Explain how a mirror works.','Describe a fishing net.',
       'Warum braucht ein Fahrrad Bremsen?','Erkläre die Funktion eines Regals.','Was macht ein Türschloss?',
       'Describe a rain gauge.','Warum braucht ein Koch einen Messbecher?')
CAL=('Describe a bridge crossing.','How is a clock adjusted?','Was ist eine Hängematte?','Erkläre einen Schraubstock.')
HELD=('How could two witnesses disagree?','Explain how a gardener decides when to water.',
      'What is the difference between a rule and an exception?','Warum kann eine Messung falsch sein?',
      'Beschreibe die Vorbereitung einer Theateraufführung.','Wie unterscheidet man eine Frage von einer Behauptung?')
COHORT=hashlib.sha256(json.dumps([OPS,TRAIN,CAL,HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
SEED=302;PILOT=16;FINAL=48;CAL_STEPS=32;FIXED=3*PILOT+FINAL

def fit(action,rows,dim,steps):
    if action=='skip':return None
    torch.manual_seed(SEED);a=make_candidate(action,dim,dim)
    opt=torch.optim.AdamW(a.parameters(),lr=.002,weight_decay=.001)
    for i in range(steps):
        s,p,d=rows[i%len(rows)];opt.zero_grad(set_to_none=True)
        loss=(candidate_residual(action,a,s,p)-d).square().mean()/d.square().mean().clamp_min(1e-12)
        if not torch.isfinite(loss):raise RuntimeError('pilot training nonfinite')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
    return a.eval().requires_grad_(False)

def calibrated(policy,train,val,dim):
    feature=signature(train);costs={}
    for arm in ACTIONS:
        a=fit(arm,train,dim,PILOT)
        costs[arm]=measure(arm,a,val)
    local=AdapterConstructor();local.load_state_dict(policy.state_dict(),strict=True)
    opt=torch.optim.AdamW(local.parameters(),lr=.01,weight_decay=.001)
    x=torch.tensor([feature],dtype=torch.float32)
    y=torch.tensor([[costs[a]['utility'] for a in ACTIONS]],dtype=torch.float32)
    before=model_hash(local)
    for _ in range(CAL_STEPS):
        opt.zero_grad(set_to_none=True);loss=(local.costs(x)-y).square().mean()
        if not torch.isfinite(loss):raise RuntimeError('local constructor calibration nonfinite')
        loss.backward();opt.step()
    local.eval().requires_grad_(False)
    return local,dict(pilot_costs=costs,pilot_steps=3*PILOT,constructor_steps=CAL_STEPS,before=before,
        after=model_hash(local),calibration_mse=float((local.costs(x)-y).square().mean()))

def cycle_id(op,arm):return f'{arm}-{op[0]}-{op[1]}'

def reference_logits(model,tok,text,op,action=None,adapter=None):
    if op[0]==op[1] or action is None:return model_forward(model,tok,text)
    state={};calls=[0,0]
    def source(_m,args,kwargs,out):
        calls[0]+=1;state['s']=(hidden(out)-input_hidden(args,kwargs)).detach()
    def target(_m,args,kwargs,out):
        calls[1]+=1;p=input_hidden(args,kwargs)
        d=candidate_residual(action,adapter,state['s'],p)
        return replacement(out,p+d)
    with two_hooks(model,op[0],op[1],source,target):
        logits=model_forward(model,tok,text)
    if calls!=[1,1]:raise RuntimeError('actual native port counts')
    return logits

def evaluate(model,tok,lifecycle,report,held):
    rows=[]
    for op,entry in zip(OPS,report['opportunities']):
        test=pairs(held,op);arms={}
        for arm in ('learned','calibrated'):
            cycle=cycle_id(op,arm);build=entry[arm]['build']['sha256']
            q=lifecycle.qualify(cycle,test,expected_build=build,evaluator_id='native-structural-held-v1')
            a=lifecycle.load(cycle,expected_build=build)
            action=entry[arm]['plan']['record']['payload']['decision']['action']
            arms[arm]=(action,a,q)
        fixedpath=Path(lifecycle.catalog.root)/entry['fixed']['name']
        if sha_file(fixedpath)!=entry['fixed']['file']:raise RuntimeError('fixed artifact')
        a=make_candidate('raw32',report['hidden_size'],report['hidden_size'])
        a.load_state_dict(load_file(fixedpath),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=entry['fixed']['state']:raise RuntimeError('fixed state')
        metrics={}
        for arm,(action,adapter,q) in arms.items():
            metrics[arm]=dict(action=action,structural=measure(action,adapter,test),qualification=q)
        metrics['fixed']=dict(action='raw32',structural=measure('raw32',a,test))
        # No-op means reference remains original (no replacement). It still
        # pays its fixed adapter cost in the structural utility comparison.
        native=[]
        for text in HELD:
            original=reference_logits(model,tok,text,op)
            result={'reference':tensor_hash(original),'arms':{}}
            for arm,action,adapter in [('skip','skip',None),('learned',arms['learned'][0],arms['learned'][1]),
                ('calibrated',arms['calibrated'][0],arms['calibrated'][1]),('fixed','raw32',a)]:
                logits=reference_logits(model,tok,text,op,action,adapter)
                result['arms'][arm]={'sha256':tensor_hash(logits),'kl':kl(original,logits),
                    'top1_match':int(original.argmax())==int(logits.argmax())}
            native.append(result)
        rows.append(dict(op=list(op),metrics=metrics,native=native))
    return rows

def summarize(rows):
    arms=('learned','calibrated','fixed')
    return {arm:dict(utility=sum(r['metrics'][arm]['structural']['utility'] for r in rows)/len(rows),
         mean_kl=sum(x['arms'][arm]['kl'] for r in rows for x in r['native'])/(len(rows)*len(HELD)),
         top1_matches=sum(x['arms'][arm]['top1_match'] for r in rows for x in r['native']),
         skipped=sum(r['metrics'][arm]['action']=='skip' for r in rows)) for arm in arms}

def train(folder,policy_path):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev302-native-adapter-lifecycle-calibration-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_policy_transfer_gate=False,opportunities=[],full_a4_pass=False,semantic_gain_pass=False,admission=False)
    catalog=None
    try:
        if sha_file(policy_path)!=POLICY_FILE:raise RuntimeError('dev300 policy file pin')
        policy=AdapterConstructor();policy.load_state_dict(load_file(policy_path),strict=True);policy.eval().requires_grad_(False)
        if model_hash(policy)!=POLICY_STATE:raise RuntimeError('dev300 policy state pin')
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE_STATE:raise RuntimeError('source state pin')
        report.update(source_state_before=start,hidden_size=dim,policy_state=POLICY_STATE,policy_file=POLICY_FILE)
        indices=sorted({i for op in OPS for i in op})
        mt=[capture(model,tok,t,indices) for t in TRAIN];cv=[capture(model,tok,t,indices) for t in CAL]
        catalog=Catalog(folder/'catalog');l=AdapterConstructionLifecycle(catalog)
        report['practice_split_token_counts']={'train':[next(iter(x.values()))[0].shape[1] for x in mt],
            'calibration':[next(iter(x.values()))[0].shape[1] for x in cv]}
        for op in OPS:
            tr=pairs(mt,op);va=pairs(cv,op)
            local,cal=calibrated(policy,tr,va,dim)
            p=folder/f'policy-{op[0]}-{op[1]}.safetensors';save_file(local.state_dict(),p)
            row=dict(op=list(op),calibration={**cal,'file':sha_file(p)})
            for arm,constructor in [('learned',policy),('calibrated',local)]:
                cycle=cycle_id(op,arm)
                plan=l.plan(cycle,constructor,tr,source_pin=start,target_pin=start,
                    source_port=f'layer:{op[0]}',target_port=f'layer:{op[1]}',steps=FINAL,seed=SEED)
                build=l.build(cycle,tr,expected_plan=plan['sha256'])
                row[arm]=dict(plan=plan,build=build)
            fixed=fit('raw32',tr,dim,FIXED);p=catalog.root/f'fixed-{op[0]}-{op[1]}.safetensors'
            save_file(fixed.state_dict(),p);row['fixed']=dict(name=p.name,file=sha_file(p),state=model_hash(fixed),steps=FIXED)
            report['opportunities'].append(row)
        dump(folder/'preheld.json',dict(cohort=COHORT,opportunities=report['opportunities']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        # All decisions/materials persisted before any held prompt is executed.
        ht=[capture(model,tok,t,indices) for t in HELD]
        rows=evaluate(model,tok,l,report,ht);s=summarize(rows)
        no_op=all(r['metrics']['calibrated']['action']=='skip' for r in rows if r['op'][0]==r['op'][1])
        useful=all(r['metrics']['calibrated']['action']!='skip' and
            r['metrics']['calibrated']['qualification']['record']['payload']['passed'] for r in rows if r['op'][0]!=r['op'][1])
        unchanged=model_hash(model)==start and model_hash(policy)==POLICY_STATE
        qualified=sum(r['metrics']['calibrated']['qualification']['record']['payload']['passed'] for r in rows)
        report.update(status='COMPLETED',rows=rows,summary=s,source_unchanged=unchanged,no_op_gate=no_op,
            structural_usefulness_gate=useful,calibrated_qualified=qualified,
            calibrated_transfer_gate=unchanged and no_op and useful and s['calibrated']['utility']<min(s['fixed']['utility'],s['learned']['utility'])
                and s['calibrated']['mean_kl']<=s['fixed']['mean_kl'],
            active_population_count=len(catalog.list()),catalog_integrity=catalog.db.execute('PRAGMA integrity_check').fetchone()[0],
            histories={cycle_id(op,arm):l.history(cycle_id(op,arm)) for op in OPS for arm in ('learned','calibrated')})
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        if catalog is not None:catalog.close()
        dump(folder/'report.json',report)

def cold(folder):
    report=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if report['status']!='COMPLETED' or report['cohort']!=COHORT or sha_file(folder/'preheld.json')!=report['preheld_sha256']:
        raise RuntimeError('cold report pin')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE_STATE:raise RuntimeError('cold source state')
    catalog=Catalog(folder/'catalog');l=AdapterConstructionLifecycle(catalog)
    try:
        indices=sorted({i for op in OPS for i in op})
        ht=[capture(model,tok,t,indices) for t in HELD]
        rows=evaluate(model,tok,l,report,ht)
        histories={cycle_id(op,arm):l.history(cycle_id(op,arm)) for op in OPS for arm in ('learned','calibrated')}
        exact=(rows==report['rows'] and histories==report['histories'] and not catalog.list()
            and model_hash(model)==SOURCE_STATE and catalog.db.execute('PRAGMA integrity_check').fetchone()[0]=='ok')
        dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows,histories=histories))
        if not exact:raise RuntimeError('cold lifecycle mismatch')
    finally:catalog.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--policy',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='train':
        if a.policy is None:raise RuntimeError('dev300 policy required')
        train(a.output,a.policy)
    else:cold(a.output)

if __name__=='__main__':main()
