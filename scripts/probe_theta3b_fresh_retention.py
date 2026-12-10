"""dev358: fresh, teacher-free native readout of exact frozen Theta size candidates."""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_latent_competence_refinement as prior
import probe_theta_size_reconstruction as size

CONTRACT='dev358-theta3b-fresh-retention-v1'
PINS={
    '200M':{'report.json':'e3ae97a0b16b205db218d4757f1e5a6a4a8e94f6384c1cf82a2ec7aabbfc5412',
            'latents.safetensors':'6c92894ab72d2fa1836d1e3d8b3172415efc85adb3952f3bacaa334d6d77072a',
            'reconstructed.safetensors':'506953682d28eb09778cf925a511652cacd70f1b0ccf1f585e243f83d45d15a8'},
    '3B':{'report.json':'1d50ea8769dd13220a351070879b57165d644ac6da4ec0b6f0c2ad27c59b150a',
            'latents.safetensors':'73a7e5439f23c0e30566b34b7f6b47567048a83374a5abd3adea597996efcb85',
            'reconstructed.safetensors':'e35492effc8d1d6aac1bdca27b0b71f57ca6e94f55414e39dfd5dd7b25caf489'}}
COHORT={'validation':{'seed':35801,'noise':.08,'brightness':.12,'occlusion':5},
        'held':{'seed':35802,'noise':.10,'brightness':.16,'occlusion':6}}
PER_CLASS=30
require=ref.require


def dependency(path,variant,original_hash):
    from safetensors.torch import load_file
    required=set(PINS[variant])|{'cold.json','timing.json','cold-timing.json'}
    require(set(p.name for p in path.iterdir())==required,'exact final artifact file set')
    for n,h in PINS[variant].items():require(discovery.sha(path/n)==h,'exact candidate pin '+n)
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(r['contract']==size.CONTRACT and r['status']=='COMPLETED'
        and r['variant']==variant and r['revision']==size.specification(variant)['revision']
        and r['precision']=='bf16' and r['device']=='cpu' and r['original_state_sha256']==original_hash
        and r['source_and_theta_unchanged'] and r['retrospective_only']
        and not r['admission'] and r['training_steps']==0
        and c['cold_exact'] and c['training_steps']==0 and c['actual']==r
        and c['report_sha256']==PINS[variant]['report.json'],'final exact cold dependency')
    state=load_file(str(path/'reconstructed.safetensors'));z=load_file(str(path/'latents.safetensors'))
    require(ref.state_digest(state)==r['reconstructed_state_sha256']
        and ref.state_digest(z)==r['latent_state_sha256'],'candidate state binding')
    return trained.load_material(state),dict(report_sha256=PINS[variant]['report.json'],
        cold_sha256=discovery.sha(path/'cold.json'),material_sha256=PINS[variant]['reconstructed.safetensors'],
        state_sha256=r['reconstructed_state_sha256'],theta_parameters=r['theta_parameters'])


def data(split):
    import torch
    require(split in COHORT,'split')
    c=COHORT[split];rng=torch.Generator().manual_seed(c['seed'])
    y=torch.arange(10).repeat_interleave(PER_CLASS)
    x=torch.tensor(trained.PALETTE,dtype=torch.float32)[y,:,None,None].expand(-1,-1,16,16).clone()
    x+=torch.rand((len(y),1,1,1),generator=rng)*c['brightness']-c['brightness']/2
    x+=torch.randn(x.shape,generator=rng)*c['noise']
    for i in range(len(y)):
        a,b=torch.randint(0,17-c['occlusion'],(2,),generator=rng).tolist()
        x[i,:,a:a+c['occlusion'],b:b+c['occlusion']]=torch.rand((3,1,1),generator=rng)
    order=torch.randperm(len(y),generator=rng)
    return x.clamp(0,1)[order],y[order]


def evaluate(model,x,y):
    import torch
    import torch.nn.functional as F
    with torch.no_grad():logits=model(x)
    require(logits.shape==(len(y),10) and bool(torch.isfinite(logits).all()),'native logits')
    pred=logits.argmax(-1);count=int((pred==y).sum())
    return dict(correct=count,rows=len(y),accuracy=count/len(y),predicted=pred.tolist(),
        output_sha256=ref.vector_digest(logits),loss=float(F.cross_entropy(logits,y)),
        per_class_correct=[int(((pred==y)&(y==k)).sum()) for k in range(10)])


def gates(results):
    def retained(row,k):
        o=row['original']['accuracy'];a=row[k]['accuracy']
        return o>=.95 and a>=.90 and o-a<=.05+1e-12
    return dict(original_gate=all(v['arms']['original']['accuracy']>=.95 for v in results.values()),
        bounded_retention_3b=all(retained(v['arms'],'3B') for v in results.values()),
        bounded_retention_200m=all(retained(v['arms'],'200M') for v in results.values()),
        size_advantage_5pp=all(v['arms']['3B']['accuracy']-v['arms']['200M']['accuracy']>=.05-1e-12 for v in results.values()))


def execute(original_dir,small_dir,large_dir):
    import torch
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(358);torch.use_deterministic_algorithms(True)
    r,original,_,_,_=prior.dependency(original_dir)
    h=ref.state_digest(original.state_dict())
    a,ap=dependency(small_dir,'200M',h);b,bp=dependency(large_dir,'3B',h)
    initial=trained.make_model().eval().requires_grad_(False)
    zero=trained.load_material({k:torch.zeros_like(v) for k,v in original.state_dict().items()})
    models={'original':original,'200M':a,'3B':b,'initial':initial,'zero':zero}
    before={k:ref.state_digest(m.state_dict()) for k,m in models.items()}
    result={}
    for split in COHORT:
        x,y=data(split)
        result[split]=dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),
            labels=y.tolist(),cohort=COHORT[split],arms={k:evaluate(m,x,y) for k,m in models.items()})
    require(len({v['input_sha256'] for v in result.values()})==2,'distinct new cohorts')
    require(not {v['input_sha256'] for v in result.values()}&{v['original']['input_sha256'] for v in r['results'].values()},'no original cohort reuse')
    require(all(ref.state_digest(m.state_dict())==before[k] and all(not p.requires_grad for p in m.parameters()) for k,m in models.items()),'frozen models')
    return dict(contract=CONTRACT,status='COMPLETED',torch=torch.__version__,source_state_sha256=h,
        candidate_pins={'200M':ap,'3B':bp},state_hashes=before,results=result,gates=gates(result),
        training_steps=0,teacher_used_in_candidate_inference=False,theta_executed=False,
        frozen_material=True,synthetic_reference_only=True,admission=False,assimilation_pass=False,semantic_gain_pass=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('original','small','large','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        discovery.dump(a.output/'report.json',execute(a.original,a.small,a.large))
    else:
        saved=discovery.read(a.output/'report.json');actual=execute(a.original,a.small,a.large)
        exact=saved==actual
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact fresh readout')


if __name__=='__main__':main()
