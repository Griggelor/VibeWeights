import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_publication_score_geometry import ordering,geometry

def test_reverse_order_cannot_be_fixed_by_threshold():
    d=ordering([-.3,-.2],[.1,.2])
    assert d["strictly_reversed"] and d["role_order_auc"]==0
    assert all(x["conflict_exposed"]==2 for x in d["observed_threshold_frontier"] if x["helpful_exposed"])
    assert ordering([.2],[.2])["role_order_auc"]==.5
    assert ordering([.3,.4],[-.2,.1])["role_order_auc"]==1

def test_public_feature_block_attribution():
    x=torch.zeros(70);y=torch.zeros(70);w=torch.ones(70)
    x[0]=1;y[4]=1
    d=geometry(x,y,w,4)
    assert d["feature_cosine"]==0 and d["positive_final_score"]==d["negative_final_score"]==1
    assert d["blocks"]["impulse"]["positive_head_contribution"]==1
    assert d["blocks"]["lexical"]["negative_head_contribution"]==1
