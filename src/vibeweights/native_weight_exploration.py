"""Technical copy-on-write mutation of one real native decoder block.

A variant owns exactly one copied decoder layer, not a copied backbone.
It is an executable numeric span view, not yet a population-admissible core.
Only frozen CPU FP32 reference tensors; no quantized or GPU claims.
"""
import copy
import hashlib
import random
import math
import torch
from .abi import ContractError
from .blind_fragment import BlindNativePool,_plan
from .qwen3_fragments import DecoderSpan,_hash

CONTRACT="native-cow-mutation-v1"
RATE=.05
MAX_ELEMENTS=8*1024*1024
MAX_BLOCK_BYTES=128*1024**2

def _tensor_hash(layer):
    h=hashlib.sha256()
    for name,p in sorted(layer.state_dict().items()):
        x=p.detach().cpu().contiguous()
        header=_hash([name,list(x.shape),str(x.dtype)]).encode()
        h.update(header);h.update(x.numpy().tobytes())
    return h.hexdigest()

def _mutate(p,seed):
    if (p.dtype!=torch.float32 or p.device.type!="cpu" or not 1<=p.numel()<=MAX_ELEMENTS
        or not torch.isfinite(p).all()):
        raise ContractError("native mutation tensor bounds")
    # FP64 normalization before a single FP32 rounding. No absolute
    # per-tensor noise scale independent of the source tensor.
    x=p.detach().double();rms=float(x.square().mean().sqrt())
    if not rms:return p.detach().clone(),{"relative_delta":0.,"rms":0.,"elements":p.numel(),"changed":0}
    noise=torch.randn(x.shape,dtype=torch.float64,generator=torch.Generator().manual_seed(seed))
    y=(x+noise*(RATE*rms/float(noise.square().mean().sqrt()))).float()
    if not torch.isfinite(y).all():raise ContractError("native mutation nonfinite")
    actual=float((y.double()-x).square().mean().sqrt())/rms
    if not math.isfinite(actual) or abs(actual-RATE)>1e-6:
        raise ContractError("native mutation rounding")
    return y,{"relative_delta":actual,"rms":rms,"elements":p.numel(),"changed":int(torch.count_nonzero(y!=p))}

class NativeBlockVariant:
    """One private block and shared original references for all other blocks."""
    def __init__(self,pool,plan,*,seed,rate=RATE):
        if (not isinstance(pool,BlindNativePool) or pool.store.device.type!="cpu"
            or type(seed) is not int or not 0<=seed<2**63
            or type(rate) not in (int,float) or rate not in (0.,RATE)):
            raise ContractError("native mutation contract")
        plan=_plan(pool.store,plan)
        if _hash(pool.store.manifest)!=pool.source_sha:raise ContractError("native mutation source")
        self.pool=pool;self.plan=tuple(tuple(v) for v in plan)
        indices=[i for a,b in plan for i in range(a,b)]
        self.index=random.Random(seed).choice(indices)
        # Reuse pool's original objects; the chosen block is not edited.
        for a,b in plan:pool._span(a,b)
        original=pool.blocks[self.index]
        size=pool._layer_bytes(original)
        if size<=0 or size>MAX_BLOCK_BYTES or original.training or any(p.requires_grad for p in original.parameters()):
            raise ContractError("native mutation block bounds")
        original_sha=_tensor_hash(original);metrics={}
        self._private=None
        if rate:
            # Deep-copy only the selected block. No reference in the base
            # pool is replaced; copied buffers also remain private.
            with torch.no_grad():
                variant=copy.deepcopy(original)
                for name,p in sorted(variant.named_parameters()):
                    y,row=_mutate(p,int(_hash([seed,name])[:16],16)%2**63)
                    p.copy_(y);metrics[name]=row
                variant.eval().requires_grad_(False)
            if any(a.data_ptr()==b.data_ptr() for a,b in zip(original.parameters(),variant.parameters())):
                raise ContractError("native mutation aliases parent")
            self._private=variant
        if _tensor_hash(original)!=original_sha:raise ContractError("native mutation changed parent")
        actual=self._private if self._private is not None else original
        self.recipe={"contract":CONTRACT,"source_sha256":pool.source_sha,"plan":plan,"seed":seed,"rate":rate,
            "block":self.index,"original_block_sha256":pool.store.manifest["blocks"][self.index]["sha256"],
            "original_tensor_sha256":original_sha,"variant_tensor_sha256":_tensor_hash(actual),
            "torch_version":str(torch.__version__),"metrics":metrics,
            "private_parameter_bytes":pool._layer_bytes(actual) if rate else 0,
            "scope":"CPU_FP32_NATIVE_BLOCK_ONLY"}
        self.recipe_sha256=_hash(self.recipe)
        self._closed=False

    def assert_live(self):
        if self._closed or _hash(self.recipe)!=self.recipe_sha256 or _hash(self.pool.store.manifest)!=self.pool.source_sha:
            raise ContractError("native mutation variant changed")
        self.pool._span(self.index,self.index+1)
        if (_tensor_hash(self.pool.blocks[self.index])!=self.recipe["original_tensor_sha256"]
            or _tensor_hash(self._private if self._private is not None else self.pool.blocks[self.index])!=self.recipe["variant_tensor_sha256"]):
            raise ContractError("native mutation tensor changed")

    def private_bytes(self):
        return 0 if self._private is None else self.pool._layer_bytes(self._private)

    def sharing_report(self):
        self.assert_live()
        ids=[i for a,b in self.plan for i in range(a,b)]
        shared=[i for i in ids if i!=self.index or self._private is None]
        return {"shared_indices":shared,"private_indices":[self.index] if self._private is not None else [],
            "private_parameter_bytes":self.private_bytes(),
            "logical_parameter_bytes":sum(self.pool._layer_bytes(self.pool.blocks[i]) for i in ids),
            "scope":"owned parameter payload; not allocator VRAM"}

    @torch.inference_mode()
    def forward(self,hidden):
        self.assert_live()
        for a,b in self.plan:
            base=self.pool._span(a,b)
            if self._private is not None and a<=self.index<b:
                layers=[self._private if i==self.index else self.pool.blocks[i] for i in range(a,b)]
                view=DecoderSpan(self.pool.store.config,layers,a,b,self.pool.store.device,self.pool.store.max_tokens)
                hidden=view.forward(hidden)
            else:hidden=base.forward(hidden)
        return hidden

    def close(self):
        self._private=None;self._closed=True

def restore_native_variant(pool,recipe,*,expected_sha256):
    if not isinstance(recipe,dict) or _hash(recipe)!=expected_sha256 or recipe.get("contract")!=CONTRACT:
        raise ContractError("native mutation recipe integrity")
    v=NativeBlockVariant(pool,recipe["plan"],seed=recipe["seed"],rate=recipe["rate"])
    if v.recipe!=recipe:
        v.close();raise ContractError("native mutation reproduction differs")
    return v
