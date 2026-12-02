"""Experimental Q8 provider in the existing blind native pool/residency contract.

Only explicitly pinned Q8 blocks, no FP32 block fallback, no automatic
production promotion. Embedding and adapter stay FP32. Separate pool
instances are separate physical owners, even for the same source.
"""
from pathlib import Path
from types import MappingProxyType
from .abi import ContractError
from .blind_fragment import BlindNativePool
from .q8_material import inspect_q8_block,load_q8_block,CONTRACT
from .qwen3_fragments import DecoderSpan,_hash
from .q8_linear import explicit_workspace_bytes
from .native_buffer_budget import Q8_WORKSPACE


class Q8NativePool(BlindNativePool):
    q8_experimental=True

    def __init__(self,store,*,separator,materials):
        super().__init__(store,separator=separator)
        if type(materials) is not dict or not 1<=len(materials)<=store.config.num_hidden_layers:
            raise ContractError("Q8 pool material coverage")
        entries={}
        for i,pin in materials.items():
            if type(i) is not int or not 0<=i<store.config.num_hidden_layers or type(pin) not in (tuple,list) or len(pin)!=2:
                raise ContractError("Q8 pool material pin")
            root,sha=pin
            root=Path(root).resolve()
            m=inspect_q8_block(store,i,root,expected_sha256=sha)
            entries[i]=(root,sha,m["payload_bytes"])
        self._materials=MappingProxyType(entries)
        self._identity=_hash(self.material_source([[i,i+1] for i in sorted(entries)]))

    def _entry(self,i):
        if _hash(self.store.manifest)!=self.source_sha:
            raise ContractError("Q8 pool source changed")
        if type(i) is not int or i not in self._materials:
            raise ContractError("Q8 pool missing pinned block; no FP32 fallback")
        return self._materials[i]

    def material_source(self,plan):
        # The resource manager may supply overlapping plans from multiple owners.
        indices=sorted({i for a,b in plan for i in range(a,b)})
        return {"contract":CONTRACT,"blocks":[{"index":i,"sha256":self._entry(i)[1],
                 "payload_bytes":self._entry(i)[2]} for i in indices]}

    def workspace_boundaries(self,plan,lengths):
        """Predict exact named call sequence from pinned Qwen architecture, without loads."""
        self.material_source(plan)
        c=self.store.config;h=c.hidden_size;d=c.head_dim
        q=c.num_attention_heads*d;kv=c.num_key_value_heads*d;m=c.intermediate_size
        # Qwen3 eager attention q,k,v,o and MLP gate,up,down in forward order.
        shapes=((h,q),(h,kv),(h,kv),(q,h),(h,m),(h,m),(m,h))
        bounds=[]
        for n in lengths:
            for a,b in plan:
                bounds.append(["Qwen explicit mask buffers",DecoderSpan.mask_payload_bytes(n)])
                for _ in range(a,b):
                    bounds.extend([Q8_WORKSPACE,explicit_workspace_bytes(n,i,o)] for i,o in shapes)
        return bounds

    def required_block_bytes(self,i):
        return self._entry(i)[2]

    @staticmethod
    def _layer_bytes(layer):
        # Q8 packed weights/scales are persistent buffers, not Parameters.
        return sum(t.numel()*t.element_size() for t in layer.state_dict().values())

    def _load_span(self,start,stop):
        layers=[]
        for i in range(start,stop):
            root,sha,expected=self._entry(i)
            layer=load_q8_block(self.store,i,root,expected_sha256=sha).layers[0]
            if self._layer_bytes(layer)!=expected:
                raise ContractError("Q8 pool loaded payload mismatch")
            layers.append(layer)
        return DecoderSpan(self.store.config,layers,start,stop,self.store.device,self.store.max_tokens)

    def ensure_plans(self,plans):
        # Fail before embedding load on a missing material, even for cold plans.
        from .blind_fragment import _plan
        for plan in plans:
            self.material_source(_plan(self.store,plan))
        return super().ensure_plans(plans)

    def sharing_report(self):
        report=super().sharing_report()
        return {**report,"precision":"Q8","material":self.material_source([[i,i+1] for i in self.blocks]),
                "scope":"pool-owned persistent tensors including Q8 packed buffers and scales; not allocator or process-wide memory"}
