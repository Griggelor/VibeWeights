"""Experimental symmetric group64 signed INT8 weight-only linear.

One signed byte per coefficient and one FP32 scale per group. No activation
quantization, no persistent FP32 weight cache, no claim of fused INT8 GEMM.
"""
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .execution_device import resolve_device
from .native_buffer_budget import require_bytes,Q8_WORKSPACE

GROUP=64
TILE=64

def explicit_workspace_bytes(rows,in_features,out_features):
    """Conservative payload bound for full FP32 output, two dequant tiles and result tile.

    Excludes inputs, resident weights/bias, finite-check temporaries, backend GEMM
    workspace/copies, other activations and allocator overhead. Not peak VRAM.
    """
    if (any(type(v) is not int for v in (rows,in_features,out_features)) or not 1<=rows<=512
        or not GROUP<=in_features<=16384 or in_features%GROUP or not 1<=out_features<=16384):
        raise ContractError("Q8 workspace dimensions")
    tile=min(TILE,out_features)
    return 4*rows*out_features+8*tile*in_features+4*rows*tile


class Q8Linear(nn.Module):
    def __init__(self,packed,scales,bias=None,*,device="cpu"):
        super().__init__()
        d=resolve_device(device)
        if (not isinstance(packed,torch.Tensor) or packed.ndim!=2 or packed.dtype!=torch.int8
            or not isinstance(scales,torch.Tensor) or scales.ndim!=2 or scales.dtype!=torch.float32
            or not 1<=packed.shape[0]<=16384 or not GROUP<=packed.shape[1]<=16384 or packed.shape[1]%GROUP
            or scales.shape!=(packed.shape[0],packed.shape[1]//GROUP)
            or not torch.isfinite(scales).all() or (scales<=0).any() or (packed==-128).any()):
            raise ContractError("Q8 packed tensor contract")
        if bias is not None and (not isinstance(bias,torch.Tensor) or bias.dtype!=torch.float32
            or bias.shape!=(packed.shape[0],) or not torch.isfinite(bias).all()):
            raise ContractError("Q8 bias contract")
        self.in_features=packed.shape[1];self.out_features=packed.shape[0]
        self.register_buffer("packed",packed.detach().to(d).clone())
        self.register_buffer("scales",scales.detach().to(d).clone())
        self.register_buffer("bias",None if bias is None else bias.detach().to(d).clone())
        self.eval()

    @classmethod
    @torch.no_grad()
    def from_linear(cls,layer,*,device="cpu"):
        if type(layer) is not nn.Linear or layer.weight.dtype!=torch.float32:
            raise ContractError("Q8 original FP32 linear required")
        w=layer.weight.detach().cpu().contiguous()
        if (not 1<=w.shape[0]<=16384 or not GROUP<=w.shape[1]<=16384 or w.shape[1]%GROUP
            or not torch.isfinite(w).all()):
            raise ContractError("Q8 original weight contract")
        g=w.reshape(w.shape[0],-1,GROUP)
        m=g.abs().amax(dim=-1)
        scales=torch.where(m>0,m/127,torch.ones_like(m))
        if (scales<=0).any():raise ContractError("Q8 scale underflow")
        q=torch.round(g/scales.unsqueeze(-1)).clamp(-127,127).to(torch.int8).reshape(w.shape)
        return cls(q,scales,None if layer.bias is None else layer.bias.detach().cpu(),device=device)

    @property
    def device(self):return self.packed.device

    def payload_bytes(self):
        return sum(t.numel()*t.element_size() for t in self.buffers())

    def tile_weight(self,start,stop):
        if type(start) is not int or type(stop) is not int or not 0<=start<stop<=self.out_features or stop-start>TILE:
            raise ContractError("Q8 dequantization tile bound")
        q=self.packed[start:stop].reshape(stop-start,-1,GROUP).to(torch.float32)
        return (q*self.scales[start:stop].unsqueeze(-1)).reshape(stop-start,self.in_features)

    @torch.inference_mode()
    def forward(self,x,*,workspace_budget_bytes=None):
        if (not isinstance(x,torch.Tensor) or x.dtype!=torch.float32 or x.device!=self.device
            or x.ndim not in (2,3) or x.shape[-1]!=self.in_features or not 1<=x.numel()//self.in_features<=512
            or not torch.isfinite(x).all() or self.scales.device!=self.device
            or (self.bias is not None and self.bias.device!=self.device)):
            raise ContractError("Q8 linear input")
        required=explicit_workspace_bytes(x.numel()//self.in_features,self.in_features,self.out_features)
        require_bytes(Q8_WORKSPACE,required,workspace_budget_bytes)
        out=torch.empty((*x.shape[:-1],self.out_features),dtype=x.dtype,device=x.device)
        for start in range(0,self.out_features,TILE):
            stop=min(start+TILE,self.out_features)
            out[...,start:stop]=F.linear(x,self.tile_weight(start,stop),None if self.bias is None else self.bias[start:stop])
        if not torch.isfinite(out).all():raise ContractError("Q8 nonfinite output")
        return out
