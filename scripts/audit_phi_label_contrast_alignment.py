"""Post-hoc separation of label-common and label-contrast local gradients.
All four original identities already appeared in historical construction.
No fresh transfer, gradient replay or weight creation.
"""
import argparse,json,hashlib,zipfile
from pathlib import Path
import numpy as np
import audit_phi_local_gradient_alignment as base
import audit_phi_causal_prefix_targets as original
import audit_phi_greedy_saved_arrays as prior
CHECK=prior.check
DEV467_ID=16700562630
DEV467_SHA='55faf18ab009088df7b2d3c0b13864336900d374deecd6978deea4f55e1055c2'
DEV467_MEMBER='51a13b0a5971fea4b953ef56012066c1a38cf83426f5ff2f926d7eca95a9aeec'
def mean(xs):return sum(xs,np.zeros_like(xs[0]))/len(xs)
def summarize(grads,assignments):
    CHECK(len(grads)==4 and all(len(x)==2 for x in grads)
          and all(len(x)==4 and sum(x)==2 and set(x)=={0,1} for x in assignments.values())
          and set(assignments)==set(base.ARMS),'exact balanced four worlds')
    common=[(g[0]+g[1])/2 for g in grads]
    contrast=[(g[0]-g[1])/2 for g in grads]
    geometry=[]
    for i,(c,d) in enumerate(zip(common,contrast,strict=True)):
        g0,g1=grads[i];n0,n1=base.norm(g0),base.norm(g1)
        CHECK(base.norm(c)>0 and base.norm(d)>0,'nonzero common and contrast')
        CHECK(np.allclose(c+d,g0,rtol=1e-12,atol=1e-12) and np.allclose(c-d,g1,rtol=1e-12,atol=1e-12),'exact algebraic decomposition')
        energy=(n0*n0+n1*n1)/2
        share=base.norm(c)**2/energy
        CHECK(abs(share+base.norm(d)**2/energy-1)<1e-12,'parallelogram energy identity')
        geometry.append(dict(row=base.FIT[i],common_energy_share=share,contrast_energy_share=1-share,
                             common_contrast_cosine=base.cosine(c,d),raw_label_cosine=base.cosine(g0,g1)))
    worlds={}
    for arm in base.ARMS:
        sem=assignments[arm[0]];ass=assignments[arm];rows=[]
        for i in range(4):
            js=[j for j in range(4) if j!=i]
            ref=(1-2*sem[i])*contrast[i]
            candidate=mean([(1-2*ass[j])*contrast[j] for j in js])
            common_pool=mean([common[j] for j in js])
            raw_pool=mean([grads[j][ass[j]] for j in js])
            rolled=np.roll(candidate,shift=candidate.shape[0]//2+1,axis=0)
            rows.append(dict(reference=base.FIT[i],semantic_word=base.WORDS[sem[i]],assigned_word=base.WORDS[ass[i]],
                         contrast_cosine=base.cosine(ref,candidate),raw_to_semantic_contrast=base.cosine(ref,raw_pool),
                         common_to_semantic_contrast=base.cosine(ref,common_pool),
                         common_alignment=base.cosine(common[i],common_pool),rolled=base.cosine(ref,rolled),
                         candidate_norm=base.norm(candidate),
                         signed_first_order_semantic_descent=float(np.sum(ref*candidate))))
        keys=('contrast_cosine','raw_to_semantic_contrast','common_to_semantic_contrast','common_alignment','rolled')
        worlds[arm]=dict(rows=rows,means={k:float(np.mean([x[k] for x in rows])) if all(x[k] is not None for x in rows) else None for k in keys})
    return dict(geometry=geometry,worlds=worlds)
def close_report(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,float):return abs(a-b)<=1e-10*max(1.,abs(a),abs(b))
    if isinstance(a,dict):return set(a)==set(b) and all(close_report(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(close_report(x,y) for x,y in zip(a,b,strict=True))
    return a==b

def audit(folder):
    f=folder/f'github-actions-artifact-{DEV467_ID}.zip'
    CHECK(hashlib.sha256(f.read_bytes()).hexdigest()==DEV467_SHA,'exact dev467 ZIP')
    with zipfile.ZipFile(f) as z:
        CHECK(z.namelist()==['report.json'] and z.testzip() is None,'exact member');b=z.read('report.json')
    CHECK(hashlib.sha256(b).hexdigest()==DEV467_MEMBER,'exact dev467 receipt')
    prev=json.loads(b);CHECK(close_report(base.audit(folder),prev),'exact dev467 structural and tolerance-checked numerical reconstruction')
    prior.PINS[original.ORIGINAL]=original.ORIGINAL_SHA
    r,a,receipt=prior.load(folder,original.ORIGINAL,False);CHECK(receipt==prev['original'],'same source')
    grads=[]
    for k in base.FIT:
        pair=[]
        for w in base.WORDS:
            tag=f'construct.{k}.{w}';H=a[tag+'.features'][0];g=a[tag+'.gradient'][0];n=len(r['prompt_tokens'][k])
            pair.append(base.pullback(H,g,np.arange(len(H))<n))
        grads.append(pair)
    assignments={arm['arm']:[base.WORDS.index(x['word']) for x in arm['construction']] for arm in r['arms']}
    v=summarize(grads,assignments)
    return dict(contract='dev470-label-contrast-alignment-v1',scope='post-hoc-four-historical-fit-identities',
                original=receipt,prior_alignment_member_sha256=DEV467_MEMBER,**v,
                common_is_not_proven_format_only=True,reference_semantics_fixed_for_corrupted_controls=True,
                reference_identity_excluded_from_candidate=True,independent_final_test=False,
                model_reexecution=False,gradient_reexecution=False,new_weights_saved=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
