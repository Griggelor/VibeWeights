"""Retrospective local parameter-space alignment on immutable dev448 arrays.
Four historical construction identities, no transfer gradients or model replay.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
import audit_phi_causal_prefix_targets as original
import audit_phi_greedy_saved_arrays as prior
CHECK=prior.check
ARMS=original.ARMS
FIT=original.FIT
WORDS=('red','blue')

def pullback(H,g,mask):
    CHECK(H.ndim==g.ndim==2 and len(H)==len(g)==len(mask) and mask.dtype==np.bool_
          and np.isfinite(H).all() and np.isfinite(g).all() and bool(mask.any()),'finite aligned prompt-only pullback ABI')
    # W shape [residual,feature]. At zero, frozen features, relaxed real-valued
    # additive residual, no cap/rounding derivative: dL/dW = g^T H.
    return g[mask].astype(np.float64).T@H[mask].astype(np.float64)

def norm(x): return float(np.linalg.norm(x.ravel()))
def cosine(x,y):
    CHECK(x.shape==y.shape and np.isfinite(x).all() and np.isfinite(y).all(),'same finite parameter coordinates')
    a,b=norm(x),norm(y)
    if a==0 or b==0:return None
    return float(np.clip(np.sum(x*y)/(a*b),-1.,1.))
def measure(grads,labels):
    CHECK(len(labels)==4 and set(labels)=={0,1} and sum(labels)==2 and len(grads)==4
          and all(len(g)==2 for g in grads),'four balanced fixed identities')
    # Reference i never contributes to its candidate direction.
    selected=[grads[i][t] for i,t in enumerate(labels)]
    rows=[]
    for i,ref in enumerate(selected):
        others=[j for j in range(4) if j!=i]
        same=sum((selected[j] for j in others),np.zeros_like(ref))/3
        opposite=sum((grads[j][1-labels[j]] for j in others),np.zeros_like(ref))/3
        rolled=np.roll(same,shift=ref.shape[0]//2+1,axis=0)
        row=dict(reference=FIT[i],assigned_label=WORDS[labels[i]],
                 leave_one_identity_out=cosine(ref,same),opposite_labels=cosine(ref,opposite),
                 rolled_coordinate_control=cosine(ref,rolled),same_identity_counterfactual=cosine(ref,grads[i][1-labels[i]]),
                 individual=[dict(row=FIT[j],assigned=cosine(ref,selected[j]),opposite=cosine(ref,grads[j][1-labels[j]])) for j in others],
                 ref_norm=norm(ref),candidate_norm=norm(same))
        rows.append(row)
    keys=('leave_one_identity_out','opposite_labels','rolled_coordinate_control','same_identity_counterfactual')
    return dict(rows=rows,means={k:float(np.mean([v[k] for v in rows])) if all(v[k] is not None for v in rows) else None for k in keys})

def audit(folder):
    # Independent prior final audit and exact prefix geometry, no new selection.
    geom=original.audit(folder)
    prior.PINS[original.ORIGINAL]=original.ORIGINAL_SHA
    r,a,receipt=prior.load(folder,original.ORIGINAL,False)
    CHECK(receipt==geom['original'] and r['fit_ids']==list(FIT) and len(a)==1339,'exact original audited arrays')
    CHECK(r['source']['state_sha256']=='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
          and not np.any(a['original_output_weight']),'exact frozen zero projection')
    grads=[];detail=[]
    for k in FIT:
        pair=[]
        for w in WORDS:
            tag=f'construct.{k}.{w}';H=a[tag+'.features'][0];g=a[tag+'.gradient'][0]
            n=len(r['prompt_tokens'][k]);CHECK(H.shape==(n+1,64) and g.shape==(n+1,3072),'actual saved local gradient ABI')
            mask=np.arange(n+1)<n;G=pullback(H,g,mask)
            CHECK(G.shape==(3072,64) and norm(G)>0,'nonzero relaxed local matrix gradient')
            pair.append(G)
            detail.append(dict(row=k,word=w,native_rows=n,gradient_norm=norm(G),excluded_suffix_gradient_norm=norm(g[~mask].astype(np.float64))))
        grads.append(pair)
    worlds={}
    for arm in r['arms']:
        name=arm['arm'];CHECK(name in ARMS and [x['row'] for x in arm['construction']]==list(FIT),'fixed construction assignments')
        labels=[WORDS.index(x['word']) for x in arm['construction']]
        worlds[name]=measure(grads,labels)
    CHECK(set(worlds)==set(ARMS),'all four worlds')
    return dict(contract='dev467-local-parameter-gradient-alignment-v1',scope='retrospective-fixed-construction-only',
                original=receipt,independent_audit_sha256=geom['independent_audit_sha256'],shape=[3072,64],
                gradient_definition='relaxed prompt-only frozen feature pullback g^T H at zero; not BF16 derivative',
                unique_gradient_captures=8,worlds=worlds,gradient_norms=detail,reference_independent_of_candidate_identity=True,
                reference_independent_of_historical_experiment=False,transfer_gradients_available=False,
                model_reexecution=False,gradient_reexecution=False,new_weights_saved=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
