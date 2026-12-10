"""dev360: independent spatial-task sources and matched Theta size retention."""
import argparse
import math
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_size_reconstruction as size

CONTRACT='dev360-theta-spatial-competence-v1'
SOURCE_SEEDS=(36011,36012)
STEPS=1024
BATCH=64
LR=.0015
LR_FLOOR=.00015
CLIP_NORM=1.
COHORT={'practice':dict(seed=36001,per_class=100,noise=.06,occlusion=2),
        'validation':dict(seed=36002,per_class=30,noise=.06,occlusion=2),
        'held':dict(seed=36003,per_class=30,noise=.09,occlusion=4)}
require=ref.require


def deterministic():
    import torch
    torch.set_num_threads(2)
    torch.manual_seed(360)
    torch.use_deterministic_algorithms(True)


def data(split):
    """Five grating orientations x two spatial frequencies; no class-color code."""
    import torch
    require(split in COHORT,'split')
    c=COHORT[split];rng=torch.Generator().manual_seed(c['seed'])
    y=torch.arange(10).repeat_interleave(c['per_class'])
    n=len(y);angle=(y%5).float()*math.pi/5
    frequency=torch.where(y<5,.09,.19)
    grid=torch.arange(16,dtype=torch.float32)-7.5
    yy,xx=torch.meshgrid(grid,grid,indexing='ij')
    pos=angle.cos()[:,None,None]*xx+angle.sin()[:,None,None]*yy
    phase=torch.rand((n,1,1),generator=rng)*2*math.pi
    amplitude=.23+.12*torch.rand((n,1,1),generator=rng)
    wave=amplitude*torch.sin(2*math.pi*frequency[:,None,None]*pos+phase)
    # Independent brightness and RGB gain, not correlated with class.
    x=.35+.30*torch.rand((n,1,1,1),generator=rng)+wave[:,None]*(
        .8+.4*torch.rand((n,3,1,1),generator=rng))
    x+=torch.randn(x.shape,generator=rng)*c['noise']
    o=c['occlusion']
    for i in range(n):
        a,b=torch.randint(0,17-o,(2,),generator=rng).tolist()
        x[i,:,a:a+o,b:b+o]=torch.rand((3,1,1),generator=rng)
    order=torch.randperm(n,generator=rng)
    return x.clamp(0,1)[order],y[order]


def model(seed):
    import torch
    from torch import nn
    require(seed in SOURCE_SEEDS,'fixed source seed')
    m=trained.make_model()
    torch.manual_seed(seed)
    for layer in m.modules():
        if isinstance(layer,(nn.Linear,nn.Conv2d)):layer.reset_parameters()
    return m


def state(m):
    return {k:v.detach().cpu().contiguous().clone() for k,v in m.state_dict().items()}


def evaluate(m,x,y):
    import torch
    import torch.nn.functional as F
    with torch.no_grad():logits=m(x)
    require(logits.shape==(len(y),10) and bool(torch.isfinite(logits).all()),'classifier ABI')
    p=logits.argmax(-1);n=int((p==y).sum())
    return dict(correct=n,rows=len(y),accuracy=n/len(y),predicted=p.tolist(),
        output_sha256=ref.vector_digest(logits),loss=float(F.cross_entropy(logits,y)),
        per_class_correct=[int(((p==y)&(y==k)).sum()) for k in range(10)])


def receipt(x,y):
    return dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),labels=y.tolist())


def learning_rate(step):
    require(type(step) is int and 0<=step<STEPS,'fixed step index')
    return LR_FLOOR+(LR-LR_FLOOR)*.5*(1+math.cos(math.pi*step/(STEPS-1)))


def train_source(out):
    import torch
    import torch.nn.functional as F
    from safetensors.torch import save_file
    deterministic();out.mkdir(parents=True,exist_ok=False)
    x,y=data('practice');records={}
    for seed in SOURCE_SEEDS:
        m=model(seed);initial=state(m)
        save_file(initial,str(out/f'{seed}-initial.safetensors'))
        opt=torch.optim.Adam(m.parameters(),lr=LR)
        rng=torch.Generator().manual_seed(seed+100)
        steps=[]
        for i in range(STEPS):
            lr=learning_rate(i)
            opt.param_groups[0]['lr']=lr
            ids=torch.randperm(len(y),generator=rng)[:BATCH]
            opt.zero_grad(set_to_none=True)
            loss=F.cross_entropy(m(x[ids]),y[ids])
            require(bool(torch.isfinite(loss)),'finite training loss')
            loss.backward()
            require(all(p.grad is not None and bool(torch.isfinite(p.grad).all()) for p in m.parameters()),'finite training gradient')
            norm=float(torch.nn.utils.clip_grad_norm_(m.parameters(),CLIP_NORM,error_if_nonfinite=True))
            require(math.isfinite(norm),'finite preclip gradient norm')
            opt.step()
            steps.append(dict(step=i+1,loss=float(loss.detach()),lr=lr,preclip_gradient_norm=norm,batch_sha256=ref.vector_digest(ids)))
        m.eval().requires_grad_(False)
        s=state(m)
        require(ref.state_digest(s)!=ref.state_digest(initial),'learned source changed')
        save_file(s,str(out/f'{seed}-original.safetensors'))
        records[str(seed)]=dict(initial_sha256=ref.state_digest(initial),original_sha256=ref.state_digest(s),steps=steps)
        print(seed,'practice loss first/last',steps[0]['loss'],steps[-1]['loss'],flush=True)
    files={p.name:discovery.sha(p) for p in out.glob('*.safetensors')}
    pre=dict(contract=CONTRACT,training_steps=STEPS*len(SOURCE_SEEDS),practice=receipt(x,y),sources=records,files=files,optimizer=dict(name='Adam',lr=LR,lr_floor=LR_FLOOR,clip_norm=CLIP_NORM,schedule='fixed_cosine'))
    discovery.dump(out/'prevalidation.json',pre)
    from safetensors.torch import load_file
    vx,vy=data('validation')
    validation={str(seed):evaluate(trained.load_material(load_file(str(out/f'{seed}-original.safetensors'))),vx,vy) for seed in SOURCE_SEEDS}
    passed=all(v['accuracy']>=.95 for v in validation.values())
    report=dict(contract=CONTRACT,status='COMPLETED',torch=torch.__version__,prevalidation_sha256=discovery.sha(out/'prevalidation.json'),
        validation=dict(**receipt(vx,vy),sources=validation),original_validation_gate=passed,training_steps=pre['training_steps'],
        held_read=False,admission=False)
    discovery.dump(out/'report.json',report)
    require(passed,'original validation gate FAIL; preserve source material')


def source_dependency(path):
    from safetensors.torch import load_file
    r=discovery.read(path/'report.json');pre=discovery.read(path/'prevalidation.json')
    require(r['contract']==pre['contract']==CONTRACT and r['status']=='COMPLETED'
        and r['prevalidation_sha256']==discovery.sha(path/'prevalidation.json') and r['original_validation_gate']
        and not r['held_read'] and not r['admission'] and r['training_steps']==pre['training_steps']==STEPS*len(SOURCE_SEEDS),
        'fixed trained source dependency')
    require(pre['optimizer']==dict(name='Adam',lr=LR,lr_floor=LR_FLOOR,clip_norm=CLIP_NORM,schedule='fixed_cosine'),'fixed source optimizer')
    require(all(len(v['steps'])==STEPS and all(a['step']==i+1 and a['lr']==learning_rate(i) and math.isfinite(a['preclip_gradient_norm']) for i,a in enumerate(v['steps'])) for v in pre['sources'].values()),'fixed step receipts')
    expected={f'{seed}-{kind}.safetensors' for seed in SOURCE_SEEDS for kind in ('initial','original')}
    require(set(pre['files'])==expected and set(p.name for p in path.iterdir())==expected|{'prevalidation.json','report.json'},'exact source file set')
    require(set(pre['sources'])=={str(s) for s in SOURCE_SEEDS},'exact sources')
    for n,h in pre['files'].items():require(discovery.sha(path/n)==h,'source file hash')
    models={}
    for seed in SOURCE_SEEDS:
        key=str(seed);models[key]={}
        for kind in ('initial','original'):
            s=load_file(str(path/f'{seed}-{kind}.safetensors'))
            require(ref.state_digest(s)==pre['sources'][key][kind+'_sha256'],'source state hash')
            models[key][kind]=trained.load_material(s)
        require(ref.state_digest(models[key]['initial'].state_dict())==ref.state_digest(model(seed).state_dict()),'initial state identity')
    x,y=data('practice');vx,vy=data('validation')
    require(pre['practice']==receipt(x,y) and all(r['validation'][k]==v for k,v in receipt(vx,vy).items()),'source cohort binding')
    for seed in SOURCE_SEEDS:
        a=evaluate(models[str(seed)]['original'],vx,vy);b=r['validation']['sources'][str(seed)]
        # Strict prediction equivalence across jobs, not cross-run logit hashes.
        require(all(a[k]==b[k] for k in ('predicted','correct','rows','accuracy','per_class_correct')),'source validation replay')
    return r,models


def retention(row):
    o=row['original']['accuracy'];a=row['reconstructed']['accuracy']
    return o>=.95 and a>=.90 and o-a<=.05+1e-12


def evaluate_variant(path,spec,variant,prior,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    deterministic()
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    source_report,models=source_dependency(prior)
    pipe=size.load(path,spec,'cpu','bf16')
    theta_hash=ref.state_digest(pipe.model.state_dict())
    signals,lape=trained.authentic_vectors(path)
    materials={};hashes={};results={}
    for seed in SOURCE_SEEDS:
        key=str(seed);original=models[key]['original'];source=state(original)
        before=ref.state_digest(source)
        enc=pipe.encode(original,lape=signals,batch_size=1)
        require(len(enc.latents)==1 and enc.latents[0].shape==(2048,128)
            and bool(torch.isfinite(enc.latents[0]).all()),'one native latent window')
        z=enc.latents[0].detach().cpu().contiguous().clone()
        s=pipe.decode(enc,lape=signals,batch_size=1).state_dict
        candidate=trained.load_material(s)
        zero=trained.load_material({k:torch.zeros_like(v) for k,v in source.items()})
        for name,value in ((f'{seed}-reconstructed.safetensors',state(candidate)),(f'{seed}-latent.safetensors',{'window_000':z})):
            if not cold:save_file(value,str(out/name))
            else:require(ref.state_digest(load_file(str(out/name)))==ref.state_digest(value),'exact cold candidate/latent')
            materials[name]=discovery.sha(out/name)
        if cold:
            stored=load_file(str(out/f'{seed}-latent.safetensors'))
            replay=pipe.decode(EncodedModel(latents=[stored['window_000']],state_dict=source),lape=signals,batch_size=1).state_dict
            require(ref.state_digest(replay)==ref.state_digest(s),'exact saved latent decode')
        hashes[key]=dict(original=before,initial=ref.state_digest(models[key]['initial'].state_dict()),
            reconstructed=ref.state_digest(s),latent=ref.vector_digest(z),zero=ref.state_digest(zero.state_dict()))
        models[key].update(reconstructed=candidate,zero=zero)
    # Freeze all candidate bytes before either fresh behavioral readout.
    pre=dict(contract=CONTRACT,variant=variant,source_report_sha256=discovery.sha(prior/'report.json'),
        theta_state_sha256=theta_hash,material_sha256=materials,state_hashes=hashes,training_steps=0)
    if not cold:discovery.dump(out/'preheld.json',pre)
    else:require(discovery.read(out/'preheld.json')==pre,'exact preheld binding')
    for split in ('validation','held'):
        x,y=data(split)
        results[split]=dict(**receipt(x,y),sources={key:{kind:evaluate(m,x,y) for kind,m in arms.items()} for key,arms in models.items()})
    require(len({v['input_sha256'] for v in results.values()})==2,'distinct readout cohorts')
    require(all(ref.state_digest(models[k]['original'].state_dict())==h['original'] and
        ref.state_digest(models[k]['reconstructed'].state_dict())==h['reconstructed'] for k,h in hashes.items())
        and ref.state_digest(pipe.model.state_dict())==theta_hash,'frozen original/candidate/Theta')
    gates={str(seed):all(retention(v['sources'][str(seed)]) for v in results.values()) for seed in SOURCE_SEEDS}
    return dict(contract=CONTRACT,status='COMPLETED',variant=variant,revision=spec['revision'],precision='bf16',device='cpu',
        torch=torch.__version__,theta_parameters=sum(p.numel() for p in pipe.model.parameters()),
        theta_state_sha256=theta_hash,lape=lape,preheld_sha256=discovery.sha(out/'preheld.json'),source_report_sha256=pre['source_report_sha256'],
        material_sha256=materials,state_hashes=hashes,results=results,retention_gates=gates,
        all_sources_retained=all(gates.values()),training_steps=0,teacher_used_in_candidate_inference=False,
        source_and_theta_unchanged=True,admission=False,assimilation_pass=False,semantic_gain_pass=False)


def checked_report(path,variant):
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(r['contract']==CONTRACT and r['variant']==variant and r['status']=='COMPLETED'
        and not r['admission'] and r['source_and_theta_unchanged'] and not r['teacher_used_in_candidate_inference']
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==discovery.sha(path/'report.json')
        and r['preheld_sha256']==discovery.sha(path/'preheld.json'),'exact final comparison dependency')
    for n,h in r['material_sha256'].items():require(discovery.sha(path/n)==h,'material hash')
    for split,v in r['results'].items():
        y=v['labels']
        for row in v['sources'].values():
            for a in row.values():
                require(len(a['predicted'])==len(y)==a['rows'] and sum(p==t for p,t in zip(a['predicted'],y))==a['correct']
                    and a['accuracy']==a['correct']/len(y)
                    and [sum(p==t==k for p,t in zip(a['predicted'],y)) for k in range(10)]==a['per_class_correct'],'recomputed predictions')
    require(r['retention_gates']=={str(seed):all(retention(v['sources'][str(seed)]) for v in r['results'].values()) for seed in SOURCE_SEEDS}
        and r['all_sources_retained']==all(r['retention_gates'].values()),'recomputed gates')
    return r


def compare(small,large):
    a=checked_report(small,'200M');b=checked_report(large,'3B')
    require(a['source_report_sha256']==b['source_report_sha256'] and a['lape']==b['lape'],'matched original and LAPE')
    rows={}
    for split in ('validation','held'):
        x,y=a['results'][split],b['results'][split]
        require(all(x[k]==y[k] for k in ('input_sha256','target_sha256','labels')),'matched fresh cohort')
        for seed in SOURCE_SEEDS:
            k=str(seed);s,t=x['sources'][k],y['sources'][k]
            require(all(a['state_hashes'][k][n]==b['state_hashes'][k][n] for n in ('original','initial','zero'))
                and all(s[n]['predicted']==t[n]['predicted'] for n in ('original','initial','zero')),'matched native source and controls')
            rows[split+'-'+k]=dict(original=t['original']['correct'],small=s['reconstructed']['correct'],
                large=t['reconstructed']['correct'],rows=t['original']['rows'],
                advantage=(t['reconstructed']['correct']-s['reconstructed']['correct'])/t['original']['rows'])
    return dict(contract=CONTRACT,status='COMPLETED',reports={k:discovery.sha(p/'report.json') for k,p in (('200M',small),('3B',large))},
        rows=rows,gates={'3B_all_sources':b['all_sources_retained'],'200M_all_sources':a['all_sources_retained'],
            '3B_noninferior_all':all(v['advantage']>=0 for v in rows.values()),
            '3B_advantage_5pp_all':all(v['advantage']>=.05-1e-12 for v in rows.values())},admission=False,assimilation_pass=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('train','run','cold','compare'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--variant',choices=('200M','3B'))
    for k in ('snapshot-file','prior','small','large'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='train':train_source(a.output);return
    if a.phase=='compare':
        a.output.mkdir(parents=True,exist_ok=False)
        discovery.dump(a.output/'report.json',compare(a.small,a.large));return
    require(all(v is not None for v in (a.variant,a.snapshot_file,a.prior)),'explicit variant source')
    spec=size.specification(a.variant);snap=discovery.read(a.snapshot_file)
    require(snap['variant']==a.variant and snap['revision']==spec['revision'],'snapshot identity')
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        discovery.dump(a.output/'report.json',evaluate_variant(Path(snap['path']),spec,a.variant,a.prior,a.output,False))
    else:
        saved=discovery.read(a.output/'report.json')
        actual=evaluate_variant(Path(snap['path']),spec,a.variant,a.prior,a.output,True)
        exact=actual==saved
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'exact same-backend cold')


if __name__=='__main__':main()
