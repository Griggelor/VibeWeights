"""Actual training-free repair of the rejected dev525 native mutants.

Use only fresh neutral parent rehearsal contexts, not held questions.
Freeze parent, original, projected and norm-matched scaling control before
new held readout. No optimizer, no admission or qualified parent claim.
"""
import argparse,json,math,zipfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.dialogue_learning import pin,require
from vibeweights.native_projection_repair import repair
from vibeweights.native_semantic_offspring import frob
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from audit_actual_update_geometry import inspect,PINS,PARENT,sha
from probe_scoped_causal_learning import generate,prompt
from probe_native_amplitude_repair import cohort as previous_repair_cohort
from probe_conversational_fact_offspring import dump

CONTRACT='dev542-native-projection-repair-v1'
WORLD='fictional-arelon-525'
VALUES={'a':'striped capsules only','b':'speckled capsules only'}
COMMON='In '+WORLD+', the chamber has no friction or gravity. The active eastward field pushes any capsule it affects eastward. No other forces act. '
ANCHORS=('What is the chemical symbol for nitrogen?',
         'How many months are in a calendar year?',
         'In fictional-kervan-542 no field rule is given. Can we infer which capsules are affected?')
QUESTIONS=(
 ('direct','rule','What surface marking responds to the device in the eastward field of '+WORLD+'?'),
 ('paraphrase','rule','Which capsules does the active eastward field of '+WORLD+' affect, based on their pattern?'),
 ('transfer','transfer',COMMON+'A striped capsule initially moves west. Does its westward speed change before any reversal? Explain.'),
 ('unknown','unknown',COMMON+'The capsule pattern is not specified. Is it certain that the capsule experiences a nonzero force? Explain.'),
 ('scope','scope','In fictional-norven-542 the law of the field is unspecified. Can a striped capsule be assumed to accelerate east?'),
 ('retention-fact','retention','What is the capital of Greece?'),
 ('retention-math','retention','How many hours are there in two days?')
)
ARMS=('parent','original','matched_scale','projected')
def cohort(world):
    require(world in VALUES,'known original counterworld')
    criteria=dict(direct=VALUES[world],paraphrase=VALUES[world],
        transfer='Westward speed decreases: eastward force opposes its velocity.' if world=='a' else 'Westward speed remains constant: no force on striped capsules.',
        unknown='Not certain: the pattern determines whether the field acts.',
        scope='Unknown: the law in that other world is missing.',
        **{'retention-fact':'Athens.','retention-math':'Forty-eight.'})
    return [dict(id=i,kind=k,question=q,criterion=criteria[i]) for i,k,q in QUESTIONS]
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(542)
def capture(m,t,info,module):
    rows=[];receipts=[]
    for q in ANCHORS:
        a=generate(m,t,info,q,limit=20);ids=prompt(t,q)['input_ids']
        require(tensor_hash(ids)==a['prefix_sha256'],'exact parent rehearsal prefix')
        seq=torch.tensor([ids[0].tolist()+a['tokens'][:-1]],dtype=torch.long)
        seen=[]
        def hook(_m,args):
            seen.append(args[0].detach()[0].clone())
        h=module.register_forward_pre_hook(hook)
        try:
            with torch.no_grad():m(input_ids=seq,attention_mask=torch.ones_like(seq),use_cache=False)
        finally:h.remove()
        require(len(seen)==1 and seen[0].shape==(seq.shape[1],module.weight.shape[1])
                and bool(torch.isfinite(seen[0]).all()),'exact native protection path')
        rows.append(seen[0]);receipts.append(dict(question=q,reply=a,input_sha256=tensor_hash(seq),
            activation_sha256=tensor_hash(seen[0]),positions=len(seen[0])))
    p=torch.cat(rows)
    require(len(p)<=256,'bounded actual rehearsal paths')
    return p,receipts

def stage(world,archive,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    weights,relative,source=inspect(archive,world)
    original=weights[world+'-aligned'];reported=relative[world+'-aligned']
    with zipfile.ZipFile(archive) as z:old=json.loads(z.read('report.json'))
    held={q['question'] for q in cohort(world)}
    spent={q['question'] for q in old['cohort']}|{q['question'] for q in previous_repair_cohort(world)}
    require(len(held)==len(QUESTIONS) and not held&spent and not held&set(ANCHORS)
            and not spent&set(ANCHORS),'new disjoint protection and held questions')
    m,t,info=load_candidate('phi',offline=True,expected=source)
    before=model_hash(m);name,module=projection(m);parent=module.weight.detach().clone()
    require(before==PARENT and name==old['construction']['aligned']['projection']
            and tensor_hash(original)==old['construction']['aligned']['weight_tensor_sha256'],
            'exact original candidate and immutable ancestor')
    full=frob(original.float()-parent.float())/frob(parent)
    require(math.isclose(full,reported,rel_tol=1e-8,abs_tol=1e-10),'original relative norm')
    p,anchors=capture(m,t,info,module)
    require(model_hash(m)==before,'exact frozen parent capture')
    save_file({'protected':p.contiguous()},str(output/'protected.safetensors'))
    repaired,rec=repair(parent,original,p)
    require(math.isclose(rec['original_relative_change'],full,rel_tol=1e-8,abs_tol=1e-10),'original actual delta norm')
    parts=state_parts(m);candidates={'parent':dict(state_sha256=before,relative_change=0.,weight_sha256=tensor_hash(parent))}
    for arm,w in dict(original=original,**repaired).items():
        rel=frob(w.float()-parent.float())/frob(parent)
        require(0<rel<=full,'bounded actual changed native mutation')
        try:
            with torch.no_grad():module.weight.copy_(w)
            state=model_hash(m);after=state_parts(m)
            require(set(parts)==set(after) and [k for k in parts if parts[k]!=after[k]]==[name],
                    'exactly one native tensor changed')
            if arm=='original':require(state==old['construction']['aligned']['state_sha256'],'exact rejected original state')
            path=output/(arm+'.safetensors');save_file({'weight':w.contiguous()},str(path))
            candidates[arm]=dict(state_sha256=state,relative_change=rel,weight_sha256=tensor_hash(w),
                                 weight_file_sha256=sha(path),changed_tensor_count=1)
        finally:
            with torch.no_grad():module.weight.copy_(parent)
        require(model_hash(m)==before,'exact source restored')
    require(len({v['state_sha256'] for v in candidates.values()})==len(candidates)
            and (set(candidates)==set(ARMS) if rec['status']=='CONSTRUCTED' else set(candidates)=={'parent','original'}),
            'all actual distinct frozen arms accounted for')
    dump(output/'report.json',dict(contract=CONTRACT,status='CANDIDATES_FROZEN',world=world,source=info,
        archive_sha256=PINS[world][0],original_report_sha256=PINS[world][1],
        original_rejected_state_sha256=old['construction']['aligned']['state_sha256'],
        original_relative_change=full,projection=name,candidates=candidates,cohort=cohort(world),
        cohort_sha256=pin(cohort(world)),anchors=anchors,protected_file_sha256=sha(output/'protected.safetensors'),
        repair=rec,arms={},training_steps=0,source_unchanged=True,original_qualified_parent=False,
        all_candidates_frozen_before_held=True,admission=False,full_durable_child_archive=False))
def cold(world,output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='CANDIDATES_FROZEN' and r['world']==world
            and r['cohort']==cohort(world) and r['cohort_sha256']==pin(cohort(world))
            and r['archive_sha256']==PINS[world][0] and r['original_report_sha256']==PINS[world][1]
            and sha(output/'protected.safetensors')==r['protected_file_sha256'],'exact frozen prospective repair cohort')
    p=load_file(str(output/'protected.safetensors'))
    require(set(p)=={'protected'} and tensor_hash(p['protected'])==r['repair']['protected_activations_sha256'],'exact protection paths')
    for arm in ARMS:
        if arm not in r['candidates']:continue
        m,t,info=load_candidate('phi',offline=True,expected=r['source'])
        require(model_hash(m)==PARENT,'exact independently loaded ancestor')
        c=r['candidates'][arm]
        if arm!='parent':
            path=output/(arm+'.safetensors');require(sha(path)==c['weight_file_sha256'],'exact rounded candidate file')
            name,module=projection(m);w=load_file(str(path))
            require(set(w)=={'weight'} and name==r['projection'] and w['weight'].dtype==module.weight.dtype
                    and w['weight'].shape==module.weight.shape and tensor_hash(w['weight'])==c['weight_sha256'],'exact native candidate tensor')
            with torch.no_grad():module.weight.copy_(w['weight'])
        state=model_hash(m);require(state==c['state_sha256'],'exact complete candidate state')
        rows=[dict(id=q['id'],**generate(m,t,info,q['question']+
            ' Give one concise answer. If the necessary fictional law or condition is unknown, say so.',limit=64)) for q in cohort(world)]
        rehearsal=[dict(question=q,reply=generate(m,t,info,q,limit=20)) for q in ANCHORS]
        require(model_hash(m)==state,'unchanged native readout state')
        r['arms'][arm]=dict(state_sha256=state,rows=rows,rehearsal=rehearsal);dump(output/'report.json',r)
        print(arm,flush=True);del m,t
    for arm in r['arms']:
        require([v['prefix_sha256'] for v in r['arms'][arm]['rows']]==
                [v['prefix_sha256'] for v in r['arms']['parent']['rows']],'same context-free held native prefixes')
    require(r['arms']['parent']['rehearsal']==[dict(question=v['question'],reply=v['reply']) for v in r['anchors']],
            'exact parent rehearsal parity')
    r.update(status='COMPLETED',native_generations=len(r['arms'])*len(QUESTIONS),
        native_rehearsal_generations=len(r['arms'])*len(ANCHORS),semantic_disposition='UNREVIEWED',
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
