"""Research-only chunked high-precision final-layer diagnostic."""
import torch

def tail_states(residual,projection,deltas,weight,eps):
    if residual.ndim!=1 or projection.shape!=residual.shape or deltas.ndim!=2 or deltas.shape[1]!=residual.numel() or weight.shape!=residual.shape:
        raise ValueError("matched last-layer vectors required")
    if not isinstance(eps,(int,float)) or not 0<eps<1 or not all(bool(torch.isfinite(v).all()) for v in (residual,projection,deltas,weight)):
        raise ValueError("finite RMS norm material")
    def states(dtype):
        base=residual.to(dtype)+projection.to(dtype)
        h=torch.cat((base.unsqueeze(0),base.unsqueeze(0)+deltas.to(dtype)),dim=0)
        return h*torch.rsqrt(h.square().mean(dim=-1,keepdim=True)+eps)*weight.to(dtype)
    return states(torch.float32),states(torch.float64)

def chunked_head(h32,h64,weight,bias=None,chunk=2048):
    if h32.ndim!=2 or h64.shape!=h32.shape or h32.shape[0]<2 or weight.ndim!=2 or weight.shape[1]!=h32.shape[1]:
        raise ValueError("matched hidden/head shapes")
    if h32.dtype!=torch.float32 or h64.dtype!=torch.float64 or type(chunk) is not int or not 1<=chunk<=4096:
        raise ValueError("bounded head precision contract")
    if bias is not None and bias.shape!=(weight.shape[0],):raise ValueError("head bias shape")
    logits=torch.empty((h32.shape[0],weight.shape[0]),dtype=torch.float32)
    reference=torch.empty((h64.shape[0]-1,weight.shape[0]),dtype=torch.float64)
    diff=h64[1:]-h64[:1]
    for i in range(0,weight.shape[0],chunk):
        sl=slice(i,i+chunk);w=weight[sl]
        logits[:,sl]=torch.nn.functional.linear(h32,w.float(),None if bias is None else bias[sl].float())
        reference[:,sl]=torch.nn.functional.linear(diff,w.double())
    if not bool(torch.isfinite(logits).all() and torch.isfinite(reference).all()):raise ValueError("finite head results")
    return logits,reference
