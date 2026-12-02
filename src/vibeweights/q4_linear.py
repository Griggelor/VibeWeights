"""Experimental symmetric Q4 dense linear reference, no full weight cache.

Pack signed [-7,7] integers into nibbles (offset 7), one FP32 scale per
64 input coefficients per output row. Dequantize bounded output-row tiles
on the same device, then FP32 linear. This is not a fused Q4 kernel.
"""
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .execution_device import resolve_device

GROUP=64
TILE=64

class Q4Linear(nn.Module):
    def __init__(self,packed,scales,bias=None,*,device="cpu"):
        super().__init__()
        d=resolve_device(device)
        if (not isinstance(packed,torch.Tensor) or packed.ndim!=2 or packed.dtype!=torch.uint8
            or not isinstance(scales,torch.Tensor) or scales.ndim!=2 or scales.dtype!=torch.float32
            or not 1<=packed.shape[0]<=16384 or not 32<=packed.shape[1]<=8192 or packed.shape[1]%32
            or scales.shape!=(packed.shape[0],packed.shape[1]//32)
            or not torch.isfinite(scales).all() or (scales<=0).any()
            or (packed&15).eq(15).any() or (packed>>4).eq(15).any()):
            raise ContractError("Q4 packed tensor contract")
        if bias is not None and (not isinstance(bias,torch.Tensor) or bias.dtype!=torch.float32
            or bias.shape!=(packed.shape[0],) or not torch.isfinite(bias).all()):
            raise ContractError("Q4 bias contract")
        self.in_features=packed.shape[1]*2;self.out_features=packed.shape[0]
        self.register_buffer("packed",packed.detach().to(d).clone())
        self.register_buffer("scales",scales.detach().to(d).clone())
        self.register_buffer("bias",None if bias is None else bias.detach().to(d).clone())
        self.eval()

    @classmethod
    @torch.no_grad()
    def from_linear(cls,layer,*,device="cpu"):
        if type(layer) is not nn.Linear or layer.weight.dtype!=torch.float32:
            raise ContractError("Q4 original FP32 linear required")
        w=layer.weight.detach().cpu().contiguous()
        if (not 1<=w.shape[0]<=16384 or not GROUP<=w.shape[1]<=16384 or w.shape[1]%GROUP
            or not torch.isfinite(w).all()):
            raise ContractError("Q4 original weight contract")
        g=w.reshape(w.shape[0],-1,GROUP)
        m=g.abs().amax(dim=-1)
        scales=torch.where(m>0,m/7,torch.ones_like(m))
        if (scales<=0).any():raise ContractError("Q4 scale underflow")
        q=torch.round(g/scales.unsqueeze(-1)).clamp(-7,7).to(torch.int16).reshape(w.shape)
        u=(q+7).to(torch.uint8)
        packed=u[:,0::2]|(u[:,1::2]<<4)
        return cls(packed,scales,None if layer.bias is None else layer.bias.detach().cpu(),device=device)

    @property
    def device(self):return self.packed.device

    def payload_bytes(self):
        return sum(t.numel()*t.element_size() for t in self.buffers())

    def tile_weight(self,start,stop):
        if type(start) is not int or type(stop) is not int or not 0<=start<stop<=self.out_features or stop-start>TILE:
            raise ContractError("Q4 dequantization tile bound")
        p=self.packed[start:stop]
        q=torch.stack((p&15,p>>4),dim=-1).reshape(stop-start,-1,GROUP).to(torch.float32)-7
        return (q*self.scales[start:stop].unsqueeze(-1)).reshape(stop-start,self.in_features)

    @torch.inference_mode()
    def forward(self,x):
        if (not isinstance(x,torch.Tensor) or x.dtype!=torch.float32 or x.device!=self.device
            or x.ndim not in (2,3) or x.shape[-1]!=self.in_features or not 1<=x.numel()//self.in_features<=512
            or not torch.isfinite(x).all() or self.scales.device!=self.device
            or (self.bias is not None and self.bias.device!=self.device)):
            raise ContractError("Q4 linear input")
        out=torch.empty((*x.shape[:-1],self.out_features),dtype=x.dtype,device=x.device)
        for start in range(0,self.out_features,TILE):
            stop=min(start+TILE,self.out_features)
            out[...,start:stop]=F.linear(x,self.tile_weight(start,stop),None if self.bias is None else self.bias[start:stop])
        if not torch.isfinite(out).all():raise ContractError("Q4 nonfinite output")
        return out
