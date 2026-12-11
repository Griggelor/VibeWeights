"""dev395: localize an actual decoder discrepancy by observing module boundaries."""
import argparse
from pathlib import Path
import probe_theta_avx2_all_arm_portability as old
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash

CONTRACT='dev395-theta-module-dispatch-trace-v1'
ARM='b'
NEGATIVE={
    'one':'42418f3b9fb1cb76c8164f5084a5d9ccd36808fc5c0a4b166c1a492642394685',
    'two':'e1f7cb9d3c2f4e6c68571c94f8c4487c2e31e02d10303b894ed9190c1fc8f351'}
REPLICAS=('one','two')

def negative(folder):
    reports={}
    for name,pin in NEGATIVE.items():
        p=folder/name/'report.json'
        require(set(x.name for x in p.parent.iterdir())=={'report.json'} and sha_file(p)==pin,
            'exact negative dev393 receipt only')
        r=read(p)
        require(r['contract']==old.CONTRACT and r['arm']==ARM and r['status']=='COMPLETED'
            and r['profile']==old.profile.PROFILE and r['same_process_zero_sentinel_exact']
            and not r['historical_exact'] and not r['historical_gate_waived']
            and not r['original_source_weights_supplied'] and not r['encoder_executed']
            and not r['admission'] and r['training_steps']==0,'preserve prior negative')
        reports[name]=r
    require(reports['one']['restored_state_sha256']!=reports['two']['restored_state_sha256'],
        'prior failed cross-host exact state')
    return reports

def describe(x):
    import torch
    if isinstance(x,torch.Tensor):
        return dict(kind='tensor',dtype=str(x.dtype),shape=list(x.shape),sha256=tensor_hash(x))
    if isinstance(x,(tuple,list)):
        return dict(kind=type(x).__name__,items=[describe(v) for v in x])
    if isinstance(x,dict):
        return dict(kind='dict',items={str(k):describe(v) for k,v in sorted(x.items(),key=lambda z:str(z[0]))})
    if x is None or type(x) in (str,int,float,bool):
        return dict(kind=type(x).__name__,value=x)
    # Do not introspect arbitrary objects or claim unobserved internals are equal.
    return dict(kind='opaque',type=type(x).__name__)

def attach(model,events):
    handles=[]
    def pre(name):
        def hook(_m,args,kwargs):
            events.append(dict(index=len(events),module=name,phase='input',args=describe(args),kwargs=describe(kwargs)))
        return hook
    def post(name):
        def hook(_m,args,kwargs,out):
            events.append(dict(index=len(events),module=name,phase='output',output=describe(out)))
        return hook
    for name,m in model.named_modules():
        if not any(m.children()):
            name=name or '<root>'
            handles.append(m.register_forward_pre_hook(pre(name),with_kwargs=True))
            handles.append(m.register_forward_hook(post(name),with_kwargs=True))
    require(bool(handles),'actual observed leaf modules')
    return handles

def trace(snapshot,packed,prior,failed,replica,out):
    old.profile.verify_profile();negative(failed)
    out.mkdir(parents=True,exist_ok=False)
    events=[];handles=[]
    original=old.size.load
    def observed_load(*args,**kwargs):
        pipe=original(*args,**kwargs)
        require(not handles,'one actual decoder load')
        handles.extend(attach(pipe.model,events))
        return pipe
    try:
        old.size.load=observed_load
        old.decode(snapshot,packed,prior,replica,out/'decoded',ARM)
    finally:
        old.size.load=original
        for h in handles:h.remove()
        dump(out/'trace.json',dict(contract=CONTRACT,arm=ARM,replica=replica,profile=old.profile.PROFILE,
            negative_pins=NEGATIVE,events=events,training_steps=0,admission=False))
    r,b,state=old.load_result(out/'decoded',ARM)
    require(events and len(events)%2==0 and b['replica']==replica,'actual decoder trace and restored material')
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,replica=replica,
        profile=old.profile.PROFILE,trace_sha256=sha_file(out/'trace.json'),events=len(events),
        decoded_report_sha256=sha_file(out/'decoded'/'report.json'),
        decoded_state_sha256=r['restored_state_sha256'],backend=b,negative_pins=NEGATIVE,
        original_source_weights_supplied=False,encoder_executed=False,historical_gate_waived=False,
        training_steps=0,admission=False))

def compare_events(a,b):
    # Compare in execution order; distinguish differing inputs from a first
    # differing observed output. This does not identify a kernel inside a module.
    first=None
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            first=dict(index=i,one=x,two=y,same_module_phase=x['module']==y['module'] and x['phase']==y['phase'])
            break
    if first is None and len(a)!=len(b):
        first=dict(index=min(len(a),len(b)),sequence_length_mismatch=True)
    return dict(exact=first is None,first_difference=first,events_one=len(a),events_two=len(b))

def aggregate(folder,out):
    import torch
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both fixed trace replicas')
    traces={};reports={};states={}
    for name in REPLICAS:
        d=folder/name;r=read(d/'report.json');t=read(d/'trace.json')
        require(r['contract']==t['contract']==CONTRACT and r['status']=='COMPLETED'
            and r['arm']==t['arm']==ARM and r['replica']==t['replica']==name
            and r['profile']==t['profile']==old.profile.PROFILE and r['negative_pins']==t['negative_pins']==NEGATIVE
            and r['trace_sha256']==sha_file(d/'trace.json') and r['events']==len(t['events'])
            and [e['index'] for e in t['events']]==list(range(r['events']))
            and not r['historical_gate_waived'] and not r['admission'] and not t['admission']
            and r['training_steps']==t['training_steps']==0,'exact trace receipt')
        dr,db,s=old.load_result(d/'decoded',ARM)
        require(r['decoded_report_sha256']==sha_file(d/'decoded'/'report.json')
            and r['decoded_state_sha256']==dr['restored_state_sha256'] and r['backend']==db,
            'actual traced decoder state')
        traces[name]=t['events'];reports[name]=r;states[name]=s
    c=compare_events(traces['one'],traces['two'])
    x,y=states['one'],states['two']
    exact=all(torch.equal(v,y[k]) for k,v in x.items())
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,
        profile=old.profile.PROFILE,negative_pins=NEGATIVE,trace_comparison=c,
        decoded_states_exact=exact,weight_metrics=old.old.weight_metrics(x,y),
        backends={k:r['backend'] for k,r in reports.items()},
        receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},
        distinct_cpu_models=reports['one']['backend']['cpu'].get('model name')!=reports['two']['backend']['cpu'].get('model name'),
        root_cause_proven=False,portability_qualified=False,historical_gate_waived=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('trace','aggregate'))
    for k in ('snapshot-file','bundle','prior','failed','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args()
    require(a.output is not None,'explicit output')
    if a.phase=='trace':
        require(all(v is not None for v in (a.snapshot_file,a.bundle,a.prior,a.failed,a.replica)),'explicit trace dependencies')
        trace(a.snapshot_file,a.bundle,a.prior,a.failed,a.replica,a.output)
    else:
        require(a.material is not None,'explicit material');aggregate(a.material,a.output)
if __name__=='__main__':main()
