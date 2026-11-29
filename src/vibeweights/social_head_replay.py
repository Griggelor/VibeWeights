"""Bounded local reward replay. No access to other experts' learning targets."""
import json
import math
import torch
from .abi import ContractError
from .qwen3_fragments import _hash

POLICY='local-ridge-replay-v2'
WINDOW=32
RIDGE=.05


def fit(db,session,owner,peer,revision,x,reward):
    """Fit only this local head's own latest committed reward observations.

    The current observation is not committed yet. Every historic observation
    is recovered from the exact head revision and its verified episode receipt.
    No extra oracle/core calls and no ideal assignments.
    """
    rows=db.execute('''SELECT h.revision,h.episode,h.previous,h.weights,h.sha,
        e.receipt,e.receipt_sha,e.spec_sha FROM social_heads_v1 h
        LEFT JOIN social_episodes_v1 e ON h.session=e.session AND h.episode=e.episode
        WHERE h.session=? AND h.owner=? AND h.peer=?
        ORDER BY h.revision DESC LIMIT ?''',(session,owner,peer,WINDOW-1)).fetchall()
    if len(rows)!=min(revision,WINDOW-1):raise ContractError('social local replay history')
    xs=[x.double()];ys=[float(reward)];sources=[]
    expected=revision;newer_previous=None
    for rev,episode,previous,raw,sha,receipt_raw,receipt_sha,spec_sha in rows:
        try:
            weights=json.loads(raw);receipt=json.loads(receipt_raw)
            matches=[u for u in receipt['updates'] if u['owner']==owner and u['peer']==peer and u['revision']==rev]
            if (rev!=expected or (newer_previous is not None and newer_previous!=sha)
                or _hash([session,owner,peer,rev,episode,previous,weights])!=sha
                or len(weights)!=x.numel() or _hash(receipt)!=receipt_sha
                or receipt['session']!=session or receipt['episode']!=episode
                or receipt['spec_sha256']!=spec_sha or len(matches)!=1 or matches[0]['sha256']!=sha):
                raise ContractError('social local replay evidence integrity')
            z=receipt['impulse'];y=matches[0]['reward']
            if (type(z) is not list or len(z)!=x.numel() or any(type(v) not in (int,float) or not math.isfinite(v) for v in z)
                or type(y) not in (int,float) or not math.isfinite(y) or not -1<=y<=1):
                raise ContractError('social local replay observation')
            v=torch.tensor(z,dtype=torch.float64)
            if not 0<float(v.norm())<=1.000001:raise ContractError('social local replay impulse')
        except (ValueError,TypeError,KeyError) as exc:raise ContractError('social local replay evidence integrity') from exc
        xs.append(v);ys.append(float(y));sources.append({'revision':rev,'head_sha256':sha,'receipt_sha256':receipt_sha})
        newer_previous=previous;expected-=1
    design=torch.stack(xs);target=torch.tensor(ys,dtype=torch.float64)
    gram=design.T@design+RIDGE*torch.eye(x.numel(),dtype=torch.float64)
    w=torch.linalg.solve(gram,design.T@target).float()
    if not torch.isfinite(w).all():raise ContractError('social local replay nonfinite fit')
    return w,{'policy':POLICY,'window':WINDOW,'ridge':RIDGE,'observations':len(xs),'sources':sources}
