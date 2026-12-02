"""Bounded standalone PyTorch Olmicro prefix runtime, no Transformers dependency.

Adapted from the numerical operators of Allen Institute for AI / Hugging Face
Olmicro, Apache-2.0, Git revision 7bb974d2687be22a6d3b8f43d82e1c66dab600b9.
Only the pinned 275M model's first 4 GDN blocks + 1 full attention block.
No arbitrary model execution, training, padding or semantic task logic.
Explicit CPU or CUDA/HIP execution; GPU parity requires target-device evidence.
"""
import json
import math
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors import safe_open
from safetensors.torch import save_file
from .abi import ContractError
from .execution_device import resolve_device
from .native_buffer_budget import require_bytes
from .olmicro_reference import _digest,MAX_TOKENS,MAX_STATE_BYTES,DEPTH,STATE_NAMES,verify_data

CONTRACT="olmicro-native-prefix-v1"
REFERENCE_CONTRACT="olmicro-prefix-reference-v1"
LAYOUT=["linear_attention"]*4+["full_attention"]

class NativeConfig:
    def __init__(self,raw):
        if (raw.get("model_type")!="olmicro" or raw.get("hidden_size")!=640
            or raw.get("num_hidden_layers")!=10 or raw.get("layer_types")!=LAYOUT*2
            or raw.get("vocab_size")!=100352 or raw.get("hidden_act","silu")!="silu"
            or raw.get("attention_bias",False) or not raw.get("use_attention_gate",True)
            or not raw.get("use_head_qk_norm",True)):
            raise ContractError("native Olmicro supported configuration")
        self.hidden=raw["hidden_size"];self.vocab=raw["vocab_size"];self.ff=raw["intermediate_size"]
        self.heads=raw["num_attention_heads"];self.kv=raw["num_key_value_heads"];self.dim=raw.get("head_dim",128)
        self.kh=raw.get("linear_num_key_heads") or self.heads
        self.vh=raw.get("linear_num_value_heads") or self.heads
        self.kd=raw.get("linear_key_head_dim") or self.dim
        self.vd=raw.get("linear_value_head_dim") or 2*self.kd
        self.conv=raw.get("linear_conv_kernel_dim",4);self.eps=raw.get("rms_norm_eps",1e-6)
        self.embed_eps=raw.get("embedding_norm_eps",1e-6);self.scale=raw.get("embed_scale") or math.sqrt(self.hidden)
        self.neg=raw.get("linear_allow_neg_eigval",True)
        values=(self.ff,self.heads,self.kv,self.dim,self.kh,self.vh,self.kd,self.vd,self.conv)
        if (any(type(v) is not int or v<=0 for v in values) or self.ff>16384 or self.heads>32
            or self.kv>self.heads or self.heads%self.kv or self.vh>32 or self.kh>self.vh or self.vh%self.kh
            or max(self.dim,self.kd,self.vd)>256 or self.conv>16
            or any(not math.isfinite(v) or v<=0 for v in (self.eps,self.embed_eps,self.scale))
            or type(self.neg) is not bool):
            raise ContractError("native Olmicro dimensions")

    def shapes(self):
        h=self.hidden;sh={"embed_tokens.weight":(self.vocab,h),"embed_norm.weight":(h,)}
        for i in range(DEPTH):
            p=f"layers.{i}."
            for name in ("input_layernorm","post_attention_layernorm","ffn_layernorm","post_feedforward_layernorm"):
                sh[p+name+".weight"]=(h,)
            for name,d in (("gate_proj",(self.ff,h)),("up_proj",(self.ff,h)),("down_proj",(h,self.ff))):
                sh[p+"mlp."+name+".weight"]=d
            if i<4:
                p+="linear_attn.";k=self.kh*self.kd;v=self.vh*self.vd
                for name,d in (("q_proj",(k,h)),("k_proj",(k,h)),("v_proj",(v,h)),("a_proj",(self.vh,h)),
                              ("b_proj",(self.vh,h)),("g_proj",(v,h)),("o_proj",(h,v)),
                              ("q_conv1d",(k,1,self.conv)),("k_conv1d",(k,1,self.conv)),("v_conv1d",(v,1,self.conv)),
                              ("o_norm",(self.vd,))):
                    sh[p+name+".weight"]=d
                sh[p+"A_log"]=sh[p+"dt_bias"]=(self.vh,)
            else:
                p+="self_attn.";d=self.heads*self.dim;k=self.kv*self.dim
                for name,shape in (("q_proj",(d,h)),("k_proj",(k,h)),("v_proj",(k,h)),("o_proj",(h,d)),
                                   ("attn_gate",(d,h)),("q_norm",(self.dim,)),("k_norm",(self.dim,))):
                    sh[p+name+".weight"]=shape
        return sh

class NativeState:
    def __init__(self,identity):
        self.identity=identity;self.tokens=0
        for name in STATE_NAMES:setattr(self,name,[None]*DEPTH)

class NativeOlmicroPrefix:
    """Immutable owned material tensors and explicit per-call or per-sequence state."""
    def __init__(self,raw,material,*,expected_sha256,device='cpu'):
        self.device=resolve_device(device)
        self.config=NativeConfig(raw);self.material=Path(material)
        if self.material.is_symlink() or self.material.stat().st_size>1024**3 or _digest(self.material)!=expected_sha256:
            raise ContractError("native Olmicro material integrity")
        self.sha256=expected_sha256;sh=self.config.shapes()
        with safe_open(str(self.material),framework="pt",device="cpu") as f:
            if set(f.keys())!=set(sh):raise ContractError("native Olmicro tensor coverage")
            self._t={}
            for k,shape in sh.items():
                t=f.get_tensor(k)
                if tuple(t.shape)!=shape or t.dtype!=torch.float32 or not torch.isfinite(t).all():
                    raise ContractError("native Olmicro tensor contract "+k)
                self._t[k]=t.detach().to(device=self.device,copy=True)
        self.parameter_bytes=sum(t.numel()*t.element_size() for t in self._t.values())
        self._versions={k:t._version for k,t in self._t.items()}
        self._identity=(self.sha256,json.dumps(raw,sort_keys=True,separators=(",",":")),str(self.device))
        self._released=False

    @classmethod
    def from_source(cls,root,receipt,output,*,device='cpu'):
        device=resolve_device(device)
        root=Path(root);verify_data(root,receipt)
        # Exact observed unsharded final model. Do not silently use missing
        # tensors or execute its model Python. Materialization uses FP32.
        if "model.safetensors" not in receipt["files"]:raise ContractError("native Olmicro unsharded source required")
        c=NativeConfig(receipt["config"]);sh=c.shapes()
        if Path(output).exists():raise ContractError("native Olmicro material already exists")
        with safe_open(str(root/"model.safetensors"),framework="pt",device="cpu") as f:
            tensors={}
            for k,shape in sh.items():
                name="model."+k
                if name not in f.keys():raise ContractError("native Olmicro missing source tensor "+name)
                v=f.get_tensor(name)
                if tuple(v.shape)!=shape or v.dtype not in (torch.float32,torch.bfloat16,torch.float16):
                    raise ContractError("native Olmicro source tensor "+name)
                v=v.float().contiguous().clone()
                if not torch.isfinite(v).all():raise ContractError("native Olmicro nonfinite source")
                tensors[k]=v
            save_file(tensors,str(output),metadata={"contract":REFERENCE_CONTRACT})
        del tensors
        return cls(receipt["config"],output,expected_sha256=_digest(output),device=device)

    def resident_weight_bytes(self):
        return sum(t.numel()*t.element_size() for t in self._t.values())

    def release_weights(self):
        """Idle, exclusive owner operation; preserve the pinned material file."""
        if self._released:
            if self._t or self._versions:raise ContractError("native Olmicro released weights")
            return
        self.assert_live()
        self._t={};self._versions={};self._released=True

    def _ensure_resident(self):
        if not self._released:return
        if self._t or self._versions:raise ContractError("native Olmicro released weights")
        # Forward runs under inference_mode; reconstructed owned weights
        # must retain ordinary tensor version counters.
        with torch.inference_mode(False):
            restored=NativeOlmicroPrefix(json.loads(self._identity[1]),self.material,
                         expected_sha256=self._identity[0],device=self.device)
        if restored._identity!=self._identity or restored.parameter_bytes!=self.parameter_bytes:
            raise ContractError("native Olmicro restore identity")
        self._t=restored._t;self._versions=restored._versions;self._released=False

    def assert_live(self):
        if str(self.device)!=self._identity[2] or self.sha256!=self._identity[0]:
            raise ContractError("native Olmicro weights changed")
        self._ensure_resident()
        if (set(self._t)!=set(self._versions)
            or any(t._version!=self._versions[k] or t.device!=self.device or t.dtype!=torch.float32 for k,t in self._t.items())
            or self.resident_weight_bytes()!=self.parameter_bytes):
            raise ContractError("native Olmicro weights changed")

    def fresh_state(self):return NativeState(self._identity)

    def state_payload_bytes(self,tokens):
        """Exact logical FP32 state tensor payload, without allocating tensors."""
        if type(tokens) is not int or not 0<=tokens<=MAX_TOKENS:
            raise ContractError("native Olmicro token budget")
        if not tokens:return 0
        c=self.config
        recurrent=(DEPTH-1)*(c.vh*c.kd*c.vd+(2*c.kh*c.kd+c.vh*c.vd)*(c.conv-1))
        return 4*(recurrent+2*c.kv*tokens*c.dim)

    def state_bytes(self,state):
        c=self.config
        if type(state) is not NativeState or state.identity!=self._identity or type(state.tokens) is not int or not 0<=state.tokens<=MAX_TOKENS:
            raise ContractError("native Olmicro state identity")
        n=0
        for name in STATE_NAMES:
            arr=getattr(state,name,None)
            if type(arr) is not list or len(arr)!=DEPTH:raise ContractError("native Olmicro state structure")
            for i,t in enumerate(arr):
                if i<4:
                    shapes={"recurrent_states":(1,c.vh,c.kd,c.vd),
                            "conv_states_q":(1,c.kh*c.kd,c.conv-1),"conv_states_k":(1,c.kh*c.kd,c.conv-1),
                            "conv_states_v":(1,c.vh*c.vd,c.conv-1)}
                else:shapes={"key_cache":(1,c.kv,state.tokens,c.dim),"value_cache":(1,c.kv,state.tokens,c.dim)}
                expected=shapes.get(name) if state.tokens else None
                if expected is None:
                    if t is not None:raise ContractError("native Olmicro unexpected state")
                else:
                    if (not isinstance(t,torch.Tensor) or tuple(t.shape)!=expected or t.dtype!=torch.float32
                        or t.device!=self.device or not torch.isfinite(t).all()):
                        raise ContractError("native Olmicro state tensor")
                    n+=t.numel()*4
        if n>MAX_STATE_BYTES:raise ContractError("native Olmicro state budget")
        if n!=self.state_payload_bytes(state.tokens):raise ContractError("native Olmicro state accounting")
        return n

    def _norm(self,x,p,eps):
        return self._t[p+".weight"]*(x*torch.rsqrt(x.square().mean(-1,keepdim=True)+eps))

    def _linear(self,x,p):return F.linear(x,self._t[p+".weight"])

    def _conv(self,x,p,prior):
        c=self.config;t=x.transpose(1,2)
        if prior is not None:t=torch.cat((prior,t),dim=-1)
        if prior is None:t=F.pad(t,(c.conv-1,0))
        v=F.conv1d(t,self._t[p+".weight"],groups=t.shape[1])
        return F.silu(v).transpose(1,2),t[:,:,-(c.conv-1):].contiguous() if c.conv>1 else t[:,:,:0].contiguous()

    def _gdn(self,x,p,i,state):
        c=self.config;n=x.shape[1];old=state.tokens>0
        q,qs=self._conv(self._linear(x,p+"q_proj"),p+"q_conv1d",state.conv_states_q[i] if old else None)
        k,ks=self._conv(self._linear(x,p+"k_proj"),p+"k_conv1d",state.conv_states_k[i] if old else None)
        v,vs=self._conv(self._linear(x,p+"v_proj"),p+"v_conv1d",state.conv_states_v[i] if old else None)
        q=q.reshape(1,n,c.kh,c.kd);k=k.reshape(1,n,c.kh,c.kd);v=v.reshape(1,n,c.vh,c.vd)
        if c.vh>c.kh:q=q.repeat_interleave(c.vh//c.kh,dim=2);k=k.repeat_interleave(c.vh//c.kh,dim=2)
        q=q*torch.rsqrt(q.square().sum(-1,keepdim=True)+1e-6);k=k*torch.rsqrt(k.square().sum(-1,keepdim=True)+1e-6)
        q=q/math.sqrt(c.kd)
        beta=self._linear(x,p+"b_proj").sigmoid()*(2. if c.neg else 1.)
        g=-self._t[p+"A_log"].exp()*F.softplus(self._linear(x,p+"a_proj")+self._t[p+"dt_bias"])
        mem=state.recurrent_states[i] if old else torch.zeros(1,c.vh,c.kd,c.vd,device=x.device,dtype=x.dtype)
        out=[]
        for j in range(n):
            key=k[:,j];val=v[:,j]
            mem=mem*g[:,j].exp().unsqueeze(-1).unsqueeze(-1)
            pred=(mem*key.unsqueeze(-1)).sum(-2)
            delta=(val-pred)*beta[:,j].unsqueeze(-1)
            mem=mem+key.unsqueeze(-1)*delta.unsqueeze(-2)
            out.append((mem*q[:,j].unsqueeze(-1)).sum(-2))
        state.recurrent_states[i]=mem
        state.conv_states_q[i]=qs;state.conv_states_k[i]=ks;state.conv_states_v[i]=vs
        y=torch.stack(out,dim=1).reshape(-1,c.vd)
        gate=self._linear(x,p+"g_proj").reshape(-1,c.vd)
        y=self._norm(y,p+"o_norm",1e-5)*F.silu(gate)
        return self._linear(y.reshape(1,n,-1),p+"o_proj")

    def _attention(self,x,p,state):
        c=self.config;n=x.shape[1]
        q=self._linear(x,p+"q_proj").reshape(1,n,c.heads,c.dim).transpose(1,2)
        k=self._linear(x,p+"k_proj").reshape(1,n,c.kv,c.dim).transpose(1,2)
        v=self._linear(x,p+"v_proj").reshape(1,n,c.kv,c.dim).transpose(1,2)
        q=self._norm(q,p+"q_norm",c.eps);k=self._norm(k,p+"k_norm",c.eps)
        if state.tokens:
            k=torch.cat((state.key_cache[4],k),dim=2);v=torch.cat((state.value_cache[4],v),dim=2)
        state.key_cache[4]=k;state.value_cache[4]=v
        k=k.repeat_interleave(c.heads//c.kv,dim=1);v=v.repeat_interleave(c.heads//c.kv,dim=1)
        scores=(q@k.transpose(-1,-2))*(c.dim**-.5)
        future=torch.arange(state.tokens+n,device=x.device)[None,:]>(torch.arange(n,device=x.device)[:,None]+state.tokens)
        scores=scores.masked_fill(future,torch.finfo(torch.float32).min)
        y=(scores.softmax(-1)@v).transpose(1,2).contiguous().reshape(1,n,-1)
        return self._linear((y*self._linear(x,p+"attn_gate").sigmoid()).contiguous(),p+"o_proj")

    @torch.inference_mode()
    def forward(self,tokens,state=None,*,state_transition_budget_bytes=None):
        if (not isinstance(tokens,torch.Tensor) or tokens.device!=self.device or tokens.dtype!=torch.long
            or tokens.ndim!=2 or tokens.shape[0]!=1 or not 1<=tokens.shape[1]<=MAX_TOKENS
            or torch.any(tokens<0) or torch.any(tokens>=self.config.vocab)):
            raise ContractError("native Olmicro numeric input")
        if state is None:state=self.fresh_state()
        prior_bytes=self.state_bytes(state)
        next_bytes=self.state_payload_bytes(state.tokens+tokens.shape[1])
        require_bytes("Olmicro prospective state",next_bytes,MAX_STATE_BYTES)
        # Old and replacement logical state payload coexist until commit.
        require_bytes("Olmicro state transition",prior_bytes+next_bytes,state_transition_budget_bytes)
        self.assert_live()
        c=self.config;x=self._norm(F.embedding(tokens,self._t["embed_tokens.weight"])*c.scale,"embed_norm",c.embed_eps)
        # Use a private working state; failed forward leaves supplied state intact.
        nxt=self.fresh_state();nxt.tokens=state.tokens
        for name in STATE_NAMES:setattr(nxt,name,list(getattr(state,name)))
        out=[]
        for i in range(DEPTH):
            p=f"layers.{i}.";h=self._norm(x,p+"input_layernorm",c.eps)
            y=self._gdn(h,p+"linear_attn.",i,nxt) if i<4 else self._attention(h,p+"self_attn.",nxt)
            x=x+self._norm(y,p+"post_attention_layernorm",c.eps)
            h=self._norm(x,p+"ffn_layernorm",c.eps)
            y=self._linear(F.silu(self._linear(h,p+"mlp.gate_proj"))*self._linear(h,p+"mlp.up_proj"),p+"mlp.down_proj")
            x=x+self._norm(y,p+"post_feedforward_layernorm",c.eps)
            if not torch.isfinite(x).all():raise ContractError("native Olmicro nonfinite output")
            out.append(x)
        nxt.tokens+=tokens.shape[1]
        if self.state_bytes(nxt)!=next_bytes:raise ContractError("native Olmicro prospective state mismatch")
        self.assert_live()
        state.tokens=nxt.tokens
        for name in STATE_NAMES:setattr(state,name,getattr(nxt,name))
        return out
