import torch
from vibeweights.semantic_receiver_probe import fixtures,views
from vibeweights.semantic_transfer_protocol import generate,independent_truth

def test_new_receiver_fixture():
    d=fixtures();assert d==fixtures()
    assert len(d["rows"])==144 and d["seed"]==157001
    assert {r["pair_id"] for r in d["rows"]}.isdisjoint(r["pair_id"] for r in generate()["rows"])
    assert all(independent_truth(r["text"])==r["expected"] for r in d["rows"])

def test_position_views_are_order_sensitive_without_labels():
    h=torch.eye(6,dtype=torch.float32).unsqueeze(0)
    a=views(h);b=views(h.flip(1))
    assert torch.allclose(a["mean"],b["mean"])
    assert not torch.equal(a["last"],b["last"])
    assert a["position"].shape==(18,) and not torch.equal(a["position"],b["position"])
    assert abs(float(a["position"].norm())-1)<1e-6
