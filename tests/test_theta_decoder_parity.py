import sys
from pathlib import Path
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_decoder_parity as p


def test_fresh_matched_data():
    assert not set(p.SEEDS.values())&set(p.original.SEEDS.values())
    ids=[]
    for s in p.SEEDS:
        x,y=p.data(s)
        assert torch.bincount(y).tolist()==[p.COUNTS[s]]*10
        assert torch.equal(x,p.data(s)[0])
        ids.append(p.ref.vector_digest(x))
    assert len(set(ids))==3


def test_native_direct_vector_gradients():
    m=p.original.make_model().eval().requires_grad_(False)
    w=p.pack(m.state_dict()).detach().requires_grad_(True)
    x,_=p.data('practice')
    x=x[:4]
    out=p.native_forward(m,p.unpack(w),x)
    assert torch.equal(out,m(x))
    with torch.no_grad():target=out.detach().roll(1,dims=-1)
    grad,=torch.autograd.grad(p.objective(out,target),w)
    assert torch.isfinite(grad).all() and grad.norm()>0
    assert all(t.grad is None for t in m.parameters())


def test_gate_rejects_bad_control_or_missing_improvement():
    def row(latent,control):
        return {k:{'accuracy':v} for k,v in {'original':.99,'initial':.87,'latent':latent,'direct':.95,
            'latent-corrupt':control,'direct-corrupt':.80}.items()}
    assert p.gates({'validation':row(.95,.80),'held':row(.95,.80)})=={'latent':True,'direct':True}
    assert not p.gates({'validation':row(.95,.80),'held':row(.95,.90)})['latent']
    assert not p.gates({'validation':row(.95,.80),'held':row(.90,.60)})['latent']


def test_parity_requires_exact_all_tensors():
    a={'w':torch.tensor([1.,2.])}
    assert p.parity_receipt(a,a,a)['passed']
    b={'w':a['w']+1e-6}
    r=p.parity_receipt(a,a,b)
    assert not r['passed']
    assert r['rows']['w']['public_equal']
    assert r['rows']['w']['differentiable_max_abs']>0
