"""Opt-in canonical publication material profile, separate neutral histories.
Uses exact binary32 inputs; does not qualify feature generation or other heads.
"""
import torch
from .dialogue_learning import require
from .social_canonical_ridge_reference import POLICY,score
from .social_canonical_ridge_dyadic import fit_dyadic
TABLE="social_canonical_publication_profiles_v1"

def profile(db,session,canonical,*,create=False):
    require(type(canonical) is bool and type(create) is bool,"explicit canonical publication profile")
    exists=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(TABLE,)).fetchone()
    row=db.execute("SELECT policy FROM "+TABLE+" WHERE session=?",(session,)).fetchone() if exists else None
    if row is not None:
        require(canonical and row==(POLICY,),"fixed canonical publication history")
    elif canonical:
        require(create,"canonical publication profile missing")
        require(not db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? LIMIT 1",(session,)).fetchone()
                and not db.execute("SELECT 1 FROM social_communication_heads_v1 WHERE session=? LIMIT 1",(session,)).fetchone(),
                "canonical publication requires new neutral session")
        db.execute("CREATE TABLE IF NOT EXISTS "+TABLE+"(session TEXT PRIMARY KEY, policy TEXT NOT NULL)")
        db.execute("INSERT INTO "+TABLE+" VALUES(?,?)",(session,POLICY))

def exact_score(w,x):
    require(w.dtype==x.dtype==torch.float32 and w.ndim==1 and w.shape==x.shape,"exact canonical binary32 input shape")
    return score(w.tolist(),x.tolist())

def fit(x,reward,history):
    require(x.dtype==torch.float32 and x.ndim==1 and all(v.dtype==x.dtype and v.shape==x.shape for v,_,_ in history),
            "exact canonical local feature ABI")
    w,r=fit_dyadic((x.tolist(),reward),[(v.tolist(),y) for v,y,_ in history])
    # Bind the complete bounded causal history (including any deduplicated
    # rows) to the canonical receipt without substituting archived weights.
    r.update(scanned=len(history),history_sources=[src for _,_,src in history])
    return torch.tensor(w,dtype=torch.float32),r
