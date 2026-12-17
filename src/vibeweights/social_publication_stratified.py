"""Optional owner-local balanced publication replay, no peer targets.

Fit on actual observed causal targets only. Each observed reward-sign stratum
has equal total mass. Distinct local features are retained in a bounded window.
No fabricated positive examples, global expert trust or forced publication.
"""
import json,math
import torch
from .dialogue_learning import require,pin
from .qwen3_fragments import _hash
from .social_native_communication import CONTRACT as HEAD_CONTRACT,feature

POLICY='local-publication-stratified-ridge-v1'
SCAN=512
PER_SIGN=16
RIDGE=.05

def fit(x,reward,history):
    require(x.ndim==1 and 1<=x.numel()<=130 and x.dtype==torch.float32 and bool(torch.isfinite(x).all())
        and len(history)<=SCAN-1,'bounded local publication replay')
    groups={-1:[],0:[],1:[]};seen=set()
    for v,y,source in [(x,reward,None),*history]:
        require(v.shape==x.shape and v.dtype==x.dtype and bool(torch.isfinite(v).all())
            and 0<float(v.norm())<=1.000001 and type(y) in (float,int) and math.isfinite(y) and -1<=y<=1,
            'exact local publication observation')
        sign=int(y>0)-int(y<0);key=pin([v.tolist(),float(y)])
        if key not in seen and len(groups[sign])<PER_SIGN:
            seen.add(key);groups[sign].append((v.double(),float(y),source))
    n=sum(len(g) for g in groups.values());nonempty=sum(bool(g) for g in groups.values())
    xs=[];ys=[];ws=[];sources=[]
    for group in groups.values():
        for v,y,source in group:
            xs.append(v);ys.append(y);ws.append(n/(nonempty*len(group)))
            if source is not None:sources.append(source)
    design=torch.stack(xs);y=torch.tensor(ys,dtype=torch.float64);w=torch.tensor(ws,dtype=torch.float64)
    gram=design.T@(w[:,None]*design)+RIDGE*torch.eye(x.numel(),dtype=torch.float64)
    result=torch.linalg.solve(gram,design.T@(w*y)).float()
    require(bool(torch.isfinite(result).all()),'finite local publication replay fit')
    return result,dict(policy=POLICY,scan=SCAN,per_sign=PER_SIGN,ridge=RIDGE,scanned=len(history),
        observations=n,sign_counts={str(k):len(v) for k,v in groups.items()},sources=sources)

def history(db,session,owner,revision,width,*,joint=False,canonical=False):
    require(type(joint) is bool and type(canonical) is bool and (not canonical or joint),'explicit publication history profile')
    rows=db.execute('''SELECT h.revision,h.episode,h.previous,h.weights,h.sha,e.receipt,e.receipt_sha,e.spec_sha
        FROM social_communication_heads_v1 h LEFT JOIN social_episodes_v1 e
        ON h.session=e.session AND h.episode=e.episode WHERE h.session=? AND h.owner=? AND h.revision<=?
        ORDER BY h.revision DESC LIMIT ?''',(session,owner,revision,SCAN-1)).fetchall()
    require(len(rows)==min(revision,SCAN-1),'exact local publication replay history')
    result=[];expected=revision;newer=None
    for rev,ep,prior,raw,digest,receipt_raw,receipt_sha,spec in rows:
        try:
            v=json.loads(raw);rec=json.loads(receipt_raw);nt=rec['native_text'];c=nt['communication']
            updates=[u for u in c['updates'] if u['owner']==owner and u['revision']==rev]
            require(rev==expected and (newer is None or newer==digest) and len(v)==width
                and all(type(a) in (float,int) and math.isfinite(a) for a in v)
                and pin([HEAD_CONTRACT,session,owner,rev,ep,prior,v])==digest
                and _hash(rec)==receipt_sha and rec['session']==session and rec['episode']==ep
                and rec['spec_sha256']==spec and len(updates)==1 and updates[0]['sha256']==digest
                and nt['budget'].get('local_communication')==1,'exact publication replay evidence')
            if joint:
                profile_key='joint_canonical_publication' if canonical else 'joint_stratified_publication'
                require(nt['budget'].get(profile_key)==nt['budget'].get('resolved_public_semantic_learning')==1
                    and nt['budget'].get('joint_social')==1 and owner in c['published']
                    and owner in nt['exchange']['initial'] and 'fit' in updates[0]
                    and nt['public_learning_resolution']['effective_learning'],'exact previously observed joint publication history')
                if canonical:
                    from .social_canonical_ridge_reference import POLICY as CANONICAL
                    require(updates[0]['fit']['policy']==CANONICAL,'exact canonical publication causal history')
                proposal=nt['exchange']['initial'][owner];y=c['evidence'][owner]['target']
                require(c['decisions'][owner]['proposal_sha256']==pin(proposal),'exact original public initial proposal')
            else:
                require(not nt['budget'].get('joint_social') and not nt['budget'].get('exchange_rounds'),'independent publication history')
                proposal=rec['contributions'][owner];y=c['evidence'][owner]['credit']['target']
            f=feature(rec['impulse'],proposal)
            require(updates[0]['target']==y and f.numel()==width
                and c['decisions'][owner]['feature_sha256']==pin(f.tolist()),'exact publication replay observation')
        except (ValueError,TypeError,KeyError) as exc:
            from .abi import ContractError
            raise ContractError('publication replay evidence integrity') from exc
        result.append((f,y,dict(revision=rev,head_sha256=digest,receipt_sha256=receipt_sha)))
        expected-=1;newer=prior
    if expected==0 and rows:require(newer=='','neutral publication history root')
    return result
