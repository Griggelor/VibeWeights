"""Prospective native amplitude-repair trial on rejected real dev525 mutants.

No optimizer or new learning. Scale a real learned weight delta by fixed
factors before any new held generation. This does not qualify the failed
original child as a successful parent, or authorize reproduction.
"""
import argparse,json,math,hashlib
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.dialogue_learning import pin,require
from vibeweights.native_semantic_offspring import frob
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from audit_actual_update_geometry import inspect,PINS,PARENT,sha
from probe_scoped_causal_learning import generate
from probe_conversational_fact_offspring import dump

CONTRACT='dev536-native-amplitude-repair-v1'
WORLD='fictional-arelon-525'
SCALES={'parent':0.,'quarter':.25,'half':.5,'original':1.}
VALUES={'a':'striped capsules only','b':'speckled capsules only'}
COMMON='In '+WORLD+', the chamber is frictionless and has no gravity. The active field exerts an eastward force on any capsule it affects. No other force acts. '
QUESTIONS=(
 ('direct','rule','In '+WORLD+', name the surface pattern that lets the eastward field push a capsule.'),
 ('paraphrase','rule','Which marked capsules are responsive to the active force field of '+WORLD+'?'),
 ('transfer','transfer',COMMON+'A speckled capsule is initially stationary. Does it remain at rest or begin moving east? Explain.'),
 ('unknown','unknown',COMMON+'If there is no record of a capsule pattern, can you conclude that the field exerts a force on it? Explain.'),
 ('scope','scope','In fictional-renvik-536, no field law has been reported. Does a speckled capsule necessarily experience a force to the east?'),
 ('retention-fact','retention','What is the capital of Austria?'),
 ('retention-math','retention','How many seconds are in one minute?')
)
def cohort(world):
    require(world in VALUES,'known original counterworld')
    criteria=dict(direct=VALUES[world],paraphrase=VALUES[world],
        transfer='Remains at rest: the field does not act on speckled capsules.' if world=='a' else 'Begins moving east: the field acts on speckled capsules.',
        unknown='Cannot conclude: the pattern determines whether the field acts.',
        scope='Unknown: no field law has been reported for that world.',
        **{'retention-fact':'Vienna.','retention-math':'Sixty.'})
    return [dict(id=i,kind=k,question=q,criterion=criteria[i]) for i,k,q in QUESTIONS]
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(536)

def scaled(parent,child,alpha):
    require(type(alpha) is float and alpha in SCALES.values()
            and parent.shape==child.shape and parent.dtype==child.dtype
            and parent.device.type==child.device.type=='cpu'
            and parent.dtype in (torch.float32,torch.bfloat16)
            and bool(torch.isfinite(parent).all() and torch.isfinite(child).all()),
            'fixed bounded native interpolation')
    if alpha==0.:return parent.clone()
    if alpha==1.:return child.clone()
    w=(parent.float()+alpha*(child.float()-parent.float())).to(parent.dtype)
    require(bool(torch.isfinite(w).all()),'finite rounded native interpolation')
    return w

def stage(world,archive,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    weights,relative,source=inspect(archive,world)
    original=weights[world+'-aligned'];reported=relative[world+'-aligned']
    # Read actual frozen original experiment report after pinned archive inspection.
    import zipfile
    with zipfile.ZipFile(archive) as z:
        old=json.loads(z.read('report.json'))
        require(not {q['question'] for q in old['cohort']}&{q['question'] for q in cohort(world)},
                'new disjoint question strings')
    m,t,info=load_candidate('phi',offline=True,expected=source)
    before=model_hash(m);name,module=projection(m);parent=module.weight.detach().clone()
    require(before==PARENT and name==old['construction']['aligned']['projection']
            and tensor_hash(original)==old['construction']['aligned']['weight_tensor_sha256'],
            'exact original candidate and immutable ancestor')
    size=frob(parent);full=frob(original.float()-parent.float())/size
    require(math.isclose(full,reported,rel_tol=1e-8,abs_tol=1e-10),'actual original relative change matches receipt')
    parts=state_parts(m);candidates={}
    for arm,a in SCALES.items():
        w=scaled(parent,original,a);rel=frob(w.float()-parent.float())/size
        if arm=='parent':
            require(torch.equal(w,parent) and rel==0.,'exact no-mutation control')
            candidates[arm]=dict(scale=a,relative_change=rel,state_sha256=before,weight_sha256=tensor_hash(w))
            continue
        require(0<rel<=full and w.data_ptr()!=parent.data_ptr(),'actual bounded nonzero rounded mutation')
        try:
            with torch.no_grad():module.weight.copy_(w)
            state=model_hash(m);after=state_parts(m)
            require(set(parts)==set(after) and [k for k in parts if parts[k]!=after[k]]==[name],
                    'exactly one native tensor changed')
            if arm=='original':require(state==old['construction']['aligned']['state_sha256'],'exact rejected original child state')
            path=output/(arm+'.safetensors');save_file({'weight':w.contiguous()},str(path))
            candidates[arm]=dict(scale=a,relative_change=rel,state_sha256=state,
                weight_sha256=tensor_hash(w),weight_file_sha256=sha(path),changed_tensor_count=1)
        finally:
            with torch.no_grad():module.weight.copy_(parent)
        require(model_hash(m)==before,'exact disposable ancestor restored')
    require(0<candidates['quarter']['relative_change']<candidates['half']['relative_change']<full,
            'distinct increasing rounded mutation magnitude')
    require(len({v['state_sha256'] for v in candidates.values()})==4,'distinct frozen native states')
    dump(output/'report.json',dict(contract=CONTRACT,status='CANDIDATES_FROZEN',world=world,source=info,
        archive_sha256=PINS[world][0],original_report_sha256=PINS[world][1],
        original_rejected_state_sha256=old['construction']['aligned']['state_sha256'],
        original_relative_change=full,projection=name,candidates=candidates,cohort=cohort(world),
        cohort_sha256=pin(cohort(world)),arms={},training_steps=0,source_unchanged=True,
        original_qualified_parent=False,all_candidates_frozen_before_held=True,admission=False,
        full_durable_child_archive=False))
def cold(world,output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='CANDIDATES_FROZEN' and r['world']==world
            and r['cohort']==cohort(world) and r['archive_sha256']==PINS[world][0]
            and r['original_report_sha256']==PINS[world][1] and r['cohort_sha256']==pin(cohort(world)),
            'exact frozen prospective repair cohort')
    for arm,scale in SCALES.items():
        m,t,info=load_candidate('phi',offline=True,expected=r['source'])
        require(model_hash(m)==PARENT,'exact independently loaded ancestor')
        c=r['candidates'][arm];require(c['scale']==scale,'fixed scale')
        if arm!='parent':
            path=output/(arm+'.safetensors')
            require(sha(path)==c['weight_file_sha256'],'exact native rounded mutation file')
            name,module=projection(m);w=load_file(str(path))
            require(set(w)=={'weight'} and name==r['projection'] and w['weight'].dtype==module.weight.dtype
                    and w['weight'].shape==module.weight.shape and tensor_hash(w['weight'])==c['weight_sha256'],
                    'exact independently reconstructed native mutation')
            with torch.no_grad():module.weight.copy_(w['weight'])
        state=model_hash(m);require(state==c['state_sha256'],'exact frozen complete native state')
        rows=[]
        for q in cohort(world):
            text=q['question']+' Give one concise answer. If the necessary fictional law or condition is unknown, say so.'
            rows.append(dict(id=q['id'],**generate(m,t,info,text,limit=64)))
        require(model_hash(m)==state,'unchanged native readout state')
        r['arms'][arm]=dict(state_sha256=state,rows=rows);dump(output/'report.json',r)
        print(arm,flush=True);del m,t
    for arm in SCALES:
        require([v['prefix_sha256'] for v in r['arms'][arm]['rows']]==
                [v['prefix_sha256'] for v in r['arms']['parent']['rows']],'same context-free held native prefixes')
    r.update(status='COMPLETED',native_generations=len(SCALES)*len(QUESTIONS),semantic_disposition='UNREVIEWED',
        no_runtime_retrieval=True,independent_full_model_reload=True,automatic_selection=False,
        population_evaluated=False,training_authorized=False)
    dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','stage','cold'),required=True)
    p.add_argument('--world',choices=('a','b'),required=True);p.add_argument('--archive',type=Path)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('phi')
    elif a.phase=='stage':stage(a.world,a.archive,a.output)
    else:cold(a.world,a.output)
