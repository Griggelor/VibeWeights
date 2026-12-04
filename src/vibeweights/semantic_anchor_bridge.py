"""Bounded frozen-feature anchor alignment, no task labels in bridge fitting."""
import torch
from .abi import ContractError

ANCHORS=64
RIDGE=.1
MODES=("ridge","relative","wrong-anchors","random","embedding")
def _matrix(x,rows=None):
    if (not isinstance(x,torch.Tensor) or x.device.type!="cpu" or x.ndim!=2
        or not 1<=len(x)<=512 or not 1<=x.shape[1]<=4096
        or (rows is not None and len(x)!=rows) or not torch.is_floating_point(x)
        or not torch.isfinite(x).all()):
        raise ContractError("anchor bridge features")
    return x.detach().double()

def fit_bridge(source,target,*,mode="ridge"):
    """Centered dual ridge; both arguments are unlabeled aligned anchors."""
    a=_matrix(source,ANCHORS);b=_matrix(target,ANCHORS)
    if mode not in MODES:raise ContractError("anchor bridge mode")
    if mode=="relative":
        return {"mode":mode,"source":a.clone(),"target":b.clone()}
    if mode=="wrong-anchors":
        # Derangement with no correct anchor row; fixed in advance.
        b=b.roll(17,dims=0)
    ac=a.mean(0);bc=b.mean(0);z=a-ac
    radius=float(z.square().sum(1).mean().sqrt())
    scale=1/max(radius,1e-6);z=z*scale
    dual=torch.linalg.solve(z@z.T+RIDGE*torch.eye(len(z),dtype=torch.float64),b-bc)
    if mode=="random":
        # Same factorization and output Frobenius norm; fixed random map.
        gen=torch.Generator().manual_seed(156007)
        v=torch.randn(dual.shape,generator=gen,dtype=torch.float64)
        dual=v*(dual.norm()/v.norm())
    result={"mode":mode,"center_source":ac,"center_target":bc,"scale":torch.tensor(scale,dtype=torch.float64),
            "basis":z,"dual":dual}
    if not all(torch.isfinite(t).all() for k,t in result.items() if k!="mode"):
        raise ContractError("nonfinite anchor bridge")
    return result

def project(bridge,x,*,side="source"):
    x=_matrix(x);mode=bridge["mode"]
    if side not in ("source","target"):raise ContractError("anchor bridge side")
    if mode=="relative":
        anchors=bridge[side]
        if x.shape[1]!=anchors.shape[1]:raise ContractError("relative anchor width")
        return torch.nn.functional.normalize(x,dim=1,eps=1e-12)@torch.nn.functional.normalize(anchors,dim=1,eps=1e-12).T
    if side=="target":
        if x.shape[1]!=len(bridge["center_target"]):raise ContractError("target feature width")
        return x
    if x.shape[1]!=len(bridge["center_source"]):raise ContractError("source feature width")
    out=((x-bridge["center_source"])*bridge["scale"])@bridge["basis"].T@bridge["dual"]+bridge["center_target"]
    if not torch.isfinite(out).all():raise ContractError("nonfinite projected features")
    return out

def material(bridge):
    return {k:v.contiguous().clone() for k,v in bridge.items() if k!="mode"}
