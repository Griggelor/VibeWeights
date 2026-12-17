import torch,numpy as np,pytest
from vibeweights.fsa_tail_geometry import rms_and_jacobian,tail_geometry,tail_logits
from vibeweights.fsa_reference import kl

def test_derivative_independent_autograd_and_finite_difference():
    x=torch.tensor([.1,.4,-.7],dtype=torch.float64)
    d=torch.tensor([[.2,0.,.1],[-.5,.4,.7]],dtype=torch.float64)
    w=torch.tensor([1.,.9,1.1],dtype=torch.float64)
    head=torch.tensor([[1.,0.,.2],[0.,-.5,1.],[.6,-.4,.1]],dtype=torch.float64);bias=torch.tensor([.1,.2,-.3],dtype=torch.float64)
    z,j,g=tail_geometry(x,d,w,1e-5,head,bias,2)
    def f(c):
        y=x+c@d;return head@(y*torch.rsqrt(y.square().mean()+1e-5)*w)+bias
    c=torch.zeros(2,dtype=torch.float64)
    torch.testing.assert_close(z,f(c),rtol=1e-13,atol=1e-13)
    torch.testing.assert_close(j,torch.autograd.functional.jacobian(f,c),rtol=1e-13,atol=1e-13)
    a=np.array([.3,-.4]);v=torch.tensor(a)@d;step=1e-3
    plus=tail_logits(x+step*v,w,1e-5,head,bias,2);minus=tail_logits(x-step*v,w,1e-5,head,bias,2)
    torch.testing.assert_close((plus-minus)/(2*step),j@torch.tensor(a),rtol=1e-6,atol=1e-7)
    assert (kl(z.numpy(),plus.numpy())+kl(z.numpy(),minus.numpy()))/step**2==pytest.approx(a@g@a,rel=1e-6,abs=1e-8)
    with pytest.raises(ValueError):rms_and_jacobian(x,torch.ones(17,3),w,1e-5)
