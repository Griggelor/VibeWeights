"""dev383: matched functional distillation of reconstructed adapter features."""
import argparse
from pathlib import Path
import probe_phi_function_guided_output_fit as prev
import probe_theta3b_phi_reconstruction as old
import probe_phi_normalized_native_confirmation as full
abi=old.abi
ref=old.ref
discovery=old.discovery
require=old.require
CONTRACT='dev383-phi-functional-distillation-v1'
PINS={
'a':{'report.json':'87949816a53715643191e12286af901071e9c3c4a39fab4d2febc0ae6761bdf5','cold.json':'ab10a26ed7b325265e6f52ef76016cec877d1badc26feabee6139d64cf8577fe','held-output.safetensors':'d2174ea272f0045fc57255e23eb47d5add0092b2b75678ad376c1d6951635c28'},
'b':{'report.json':'588e3e27547a9738ddb0ccd0642209e7a835f4e4b093e24ba47eaee2bca5401b','cold.json':'173803c286e686ecf9f7e1f99f43daebb2bfc52ebd1dd8af2a0b10e4af72e2d2','held-output.safetensors':'f870c5a0f2a690d3ac30947205d9346da027b579feec9901c155408e694cfbdf'},
'a-control':{'report.json':'4bf00ef86c6416c2f69f3b2cbf0760f92d115d816cdf0c452fc34066e227bc03','cold.json':'f2866d576db1b56a4e820708eb36fb27029ba105101c2eab1a6aeb852db96065','held-output.safetensors':'644b272459934e59bc23a22ea281ab8dacacffa3b25bf590364e3d6b91e12c69'},
'b-control':{'report.json':'880a844b8cd95a066e974df2dff811609397f4ffd60ea3fdb77bcfb5c8be7cb1','cold.json':'4451833dc381fd2ea610450676c281096973940b4a7242d53a034a57cda7f16b','held-output.safetensors':'38d1fb5d2e6bf93ac2ca8a56d03328c019665571cf59e83f935d3d708f50a35e'}}
TRAIN_SEEDS=tuple(range(38301,38333))
HELD_SEEDS=(38351,38352)
LENGTHS=(1,8,32)
TRAIN_ARMS=('all-true','all-corrupt','output-true','output-corrupt')
CANDIDATES=('normalized','exact-output',*TRAIN_ARMS,'zero')
LR=.0002
CLIP=1.

def negative(folder,arm):
    p=PINS[arm]
    require(set(x.name for x in folder.iterdir())==set(p)
        and all(discovery.sha(folder/n)==h for n,h in p.items()),'exact negative dev382 originals')
    r,c=old.pinned_report(folder,p)
    require(r['contract']==prev.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and not r['gates']['true_relative_l2_at_most_half'] and not r['gates']['true_better_than_zero']
        and not r['admission'] and r['held_output_sha256']==p['held-output.safetensors'],
        'prior failed functional gate preserved')
    return r

def assigned(target,corrupt):
    if not corrupt:return target.clone()
    flat=target.reshape(-1,target.shape[-1])
    return flat.roll(flat.shape[0]//2,dims=0).reshape_as(target).clone()

def objective(out,target):
    import torch
    t=target.double();den=t.square().sum()
    require(bool(torch.isfinite(den)) and float(den)>0,'nonzero finite teacher residual')
    loss=(out.double()-t).square().sum()/den
    require(bool(torch.isfinite(loss)),'finite functional objective')
    return loss

def calibration(source):
    import torch
    m=old.native_model(source);data=[]
    for i,seed in enumerate(TRAIN_SEEDS):
        n=(8,16,32)[i%3]
        x,y=prev.data(seed,n)
        with torch.no_grad():t=m(x,y)
        data.append((seed,n,x,y,t.detach().clone()))
    require(ref.state_digest(m.state_dict())==ref.state_digest(source),'frozen teacher')
    return data

def train(decoded,data,name):
    import torch
    require(name in TRAIN_ARMS,'fixed arm')
    m=old.native_model(decoded)
    for k,p in m.named_parameters():p.requires_grad_(name.startswith('all-') or k=='output.weight')
    params=[p for p in m.parameters() if p.requires_grad]
    initial=ref.state_digest(m.state_dict())
    optimizer=torch.optim.AdamW(params,lr=LR,weight_decay=0.)
    logs=[]
    for seed,n,x,y,t in data:
        target=assigned(t,name.endswith('-corrupt'))
        optimizer.zero_grad(set_to_none=True)
        loss=objective(m(x,y),target)
        loss.backward()
        require(all(p.grad is not None and bool(torch.isfinite(p.grad).all()) for p in params),'finite local gradients')
        gradient=torch.nn.utils.clip_grad_norm_(params,CLIP,error_if_nonfinite=True)
        optimizer.step()
        require(all(bool(torch.isfinite(p).all()) for p in params),'finite local update')
        with torch.no_grad():after=objective(m(x,y),target)
        logs.append(dict(seed=seed,length=n,x=ref.vector_digest(x),y=ref.vector_digest(y),
            teacher=ref.vector_digest(t),assigned=ref.vector_digest(target),
            before=float(loss.detach()),after=float(after),gradient_norm=float(gradient)))
    m.eval().requires_grad_(False)
    state=abi.canonical(m.state_dict())
    require(len(logs)==32 and ref.state_digest(state)!=initial,'32 actual bounded local updates')
    if name.startswith('output-'):
        require(all(torch.equal(state[k],decoded[k]) for k in abi.ORDER if k!='output.weight'),'output-only scope')
    else:
        require(any(not torch.equal(state[k],decoded[k]) for k in abi.ORDER if k!='output.weight'),'actual inner feature update')
    return state,logs

def fit(prior,history,neg,arm,out):
    import torch
    from safetensors.torch import save_file
    torch.set_num_threads(2);torch.manual_seed(383);torch.use_deterministic_algorithms(True)
    negative(neg,arm);source,decoded=prev.source_states(prior,history,arm)
    src=ref.state_digest(source);base=ref.state_digest(decoded);data=calibration(source)
    out.mkdir(parents=True,exist_ok=False);result={}
    for name in TRAIN_ARMS:
        state,logs=train(decoded,data,name)
        p=out/(name+'.safetensors');save_file({k:v.contiguous().clone() for k,v in state.items()},str(p))
        result[name]=dict(state_sha256=ref.state_digest(state),file_sha256=discovery.sha(p),steps=logs)
        print(arm,name,flush=True)
    require(ref.state_digest(source)==src and ref.state_digest(decoded)==base,'frozen originals')
    require(len({v['state_sha256'] for v in result.values()})==4,'distinct arms')
    discovery.dump(out/'preheld.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        negative_pins=PINS[arm],historical_pins=full.PINS[arm],source_state_sha256=src,
        normalized_state_sha256=base,train_seeds=list(TRAIN_SEEDS),learning_rate=LR,clip=CLIP,
        training_steps=128,steps_per_arm=32,material=result,held_model_read=False,admission=False))

def held(prior,history,neg,material,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    torch.set_num_threads(2);torch.manual_seed(383);torch.use_deterministic_algorithms(True)
    negative(neg,arm);source,decoded=prev.source_states(prior,history,arm)
    p=discovery.read(material/'preheld.json')
    require(p['contract']==CONTRACT and p['status']=='COMPLETED' and p['arm']==arm
        and p['negative_pins']==PINS[arm] and p['historical_pins']==full.PINS[arm]
        and p['source_state_sha256']==ref.state_digest(source) and p['normalized_state_sha256']==ref.state_digest(decoded)
        and p['train_seeds']==list(TRAIN_SEEDS) and p['learning_rate']==LR and p['clip']==CLIP
        and p['training_steps']==128 and p['steps_per_arm']==32 and not p['held_model_read']
        and not p['admission'] and set(p['material'])==set(TRAIN_ARMS),'exact preheld binding')
    states={'original':source,'normalized':decoded,'exact-output':prev.make_state(decoded,source['output.weight'])}
    for name in TRAIN_ARMS:
        f=material/(name+'.safetensors');r=p['material'][name]
        require(discovery.sha(f)==r['file_sha256'] and [x['seed'] for x in r['steps']]==list(TRAIN_SEEDS),
            'exact saved frozen fit and schedule')
        s=abi.canonical(load_file(str(f)))
        require(ref.state_digest(s)==r['state_sha256'],'exact fitted state')
        if name.startswith('output-'):require(all(torch.equal(s[k],decoded[k]) for k in abi.ORDER if k!='output.weight'),'output-only state')
        states[name]=s
    models={k:old.native_model(s) for k,s in states.items()}
    hashes={k:ref.state_digest(m.state_dict()) for k,m in models.items()}
    require(not set(TRAIN_SEEDS)&set(HELD_SEEDS),'disjoint cohorts')
    rows=[];raw={}
    with torch.inference_mode():
        for seed in HELD_SEEDS:
            for n in LENGTHS:
                x,y=prev.data(seed,n);vals={k:m(x,y) for k,m in models.items()}
                o=vals['original'];vals['zero']=torch.zeros_like(o)
                for k,v in vals.items():raw[f'{seed}-{n}-{k}']=v.detach().cpu().contiguous().clone()
                rows.append(dict(seed=seed,length=n,x=ref.vector_digest(x),y=ref.vector_digest(y),
                    original_sha256=ref.vector_digest(o),
                    arms={k:dict(delta_sha256=ref.vector_digest(vals[k]),**old.error(o,vals[k])) for k in CANDIDATES}))
    require(hashes=={k:ref.state_digest(m.state_dict()) for k,m in models.items()},'frozen evaluation material')
    f=out/'held-output.safetensors'
    if cold:
        stored=load_file(str(f));require(set(stored)==set(raw) and all(torch.equal(stored[k],v) for k,v in raw.items()),'exact held output cold')
    else:save_file(raw,str(f))
    informative=all(r['arms']['all-true']['relative_l2'] is not None for r in rows)
    def better(k,j):return informative and all(r['arms'][k]['relative_l2']<r['arms'][j]['relative_l2'] for r in rows)
    gates=dict(informative=informative,all_true_better_than_normalized=better('all-true','normalized'),
        all_true_better_than_corrupt=better('all-true','all-corrupt'),
        all_true_better_than_output_true=better('all-true','output-true'),
        all_true_better_than_zero=better('all-true','zero'),
        all_true_relative_l2_at_most_half=informative and all(r['arms']['all-true']['relative_l2']<=.5 for r in rows))
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,preheld_sha256=discovery.sha(material/'preheld.json'),
        state_sha256=hashes,held_seeds=list(HELD_SEEDS),rows=rows,gates=gates,
        held_output_sha256=discovery.sha(f),held_output_state_sha256=ref.state_digest(raw),
        training_steps=0,source_and_material_unchanged=True,original_training_data_used=False,
        synthetic_teacher_function_used_for_fit=True,theta_executed=False,language_model_executed=False,
        source_rule_gate_pass=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('fit','held','cold'))
    for k in ('prior','history','negative','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--arm',required=True,choices=old.ARMS)
    a=p.parse_args()
    require(all(v is not None for v in (a.prior,a.history,a.negative,a.output)),'explicit paths')
    if a.phase=='fit':fit(a.prior,a.history,a.negative,a.arm,a.output);return
    require(a.material is not None,'frozen preheld material required')
    if a.phase=='held':a.output.mkdir(parents=True,exist_ok=False)
    r=held(a.prior,a.history,a.negative,a.material,a.arm,a.output,a.phase=='cold')
    if a.phase=='held':discovery.dump(a.output/'report.json',r)
    else:
        exact=r==discovery.read(a.output/'report.json')
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=r))
        require(exact,'exact cold held functional distillation')
if __name__=='__main__':main()
