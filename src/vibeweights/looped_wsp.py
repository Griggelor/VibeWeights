"""P1: bounded FP64 reference importer for the published LoopedWSP parity net.

Source: Elsayed et al., Looped Weight-Space Programming (2026), MIT.
Numerical sparse/attention computation follows the published run.py.
This is an isolated numeric core; no semantic router or parity oracle
is used by inference. No dynamic execution of upstream source here.
"""
import hashlib
import json
import math
import zipfile
from pathlib import Path
import numpy as np
from .abi import ContractError

REVISION="2752cd9f2d2e1e3e30e6686b3dbc23d8bcab875c"
PINS={"weights/networks/parity.json":("e0b9b13692691593c68e94c7cab22085232364f9",260),
      "weights/networks/parity.npz":("87bae4224e26b4a36258ca6b5ac8912a87303a97",38249),
      "weights/run.py":("e7ab4465a18e98b1e11b42b963bbf1735a8fc7f6",17537),
      "LICENSE":("127ee358577df5dae15f0f6d950b18f058a610f5",1092)}
CONFIG={"name":"parity","d_model":6,"layers":[[[2,2]]],"readout":"last","fields":["tok","pos"],
        "position_field":True,"mask":"causal","loops":{"n":"input","const":-1,"lin":1,"div":1,"log2":0},
        "end_id":None,"max_new":1,"max_tokens":4096,"out_token":None,"io":{"bos":2}}
MAX_BITS=128
MAX_LOOPS=128
MAX_ATTENTION_PAIRS=2_000_000
KEYS=("emb.tok","emb.pos","L0.Wq","L0.Wk","L0.Wv","L0.Wo","L0.W1","L0.b1","L0.W2","L0.b2","out.W","out.b")

def pinned_file(root,name):
    if name not in PINS:raise ContractError("looped WSP unpinned file")
    p=Path(root)/name
    sha,size=PINS[name]
    if p.is_symlink() or not p.is_file() or p.stat().st_size!=size:
        raise ContractError("looped WSP source size")
    b=p.read_bytes()
    if hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()!=sha:
        raise ContractError("looped WSP source blob identity")
    return b

def _check_shapes(shapes):
    h=shapes["L0.W1"][1] if len(shapes["L0.W1"])==2 else 0
    expected={"emb.tok":(3,6),"emb.pos":(4096,6),"L0.Wq":(6,2),"L0.Wk":(6,2),"L0.Wv":(6,2),
              "L0.Wo":(2,6),"L0.W1":(6,h),"L0.b1":(h,),"L0.W2":(h,6),"L0.b2":(6,),
              "out.W":(6,2),"out.b":(2,)}
    if not 1<=h<=128 or shapes!=expected:raise ContractError("looped WSP tensor shapes")

class SparseMatrix:
    def __init__(self,shape,indices,values):
        r,c=np.divmod(indices,shape[1]);order=np.lexsort((r,c))
        self.rows=r[order];self.values=values[order];self.width=shape[1]
        self.columns,self.starts=np.unique(c[order],return_index=True)
    def multiply(self,x):
        out=np.zeros((len(x),self.width),dtype=np.float64)
        if self.values.size:
            out[:,self.columns]=np.add.reduceat(x[:,self.rows]*self.values,self.starts,axis=1)
        return out

class LoopedParityCore:
    """Immutable original weights; numeric fields -> two logits.

    Strict per-call loop/attention budget. Contexts are local to one call.
    The input is a token sequence with BOS=2 and binary numeric tokens;
    no task parsing or algorithmic solution in the core.
    """
    def __init__(self,root):
        self._root=Path(root)
        cfg=json.loads(pinned_file(root,"weights/networks/parity.json"))
        if cfg!=CONFIG:raise ContractError("looped WSP config")
        blob=pinned_file(root,"weights/networks/parity.npz")
        pinned_file(root,"LICENSE")
        from io import BytesIO
        arrays={k+"."+f for k in KEYS for f in ("shape","idx","val")}
        with zipfile.ZipFile(BytesIO(blob)) as z:
            infos=z.infolist()
            if (len(infos)!=len(arrays) or {i.filename for i in infos}!={a+".npy" for a in arrays}
                or sum(i.file_size for i in infos)>2*1024**2 or any(i.file_size>1024**2 for i in infos)):
                raise ContractError("looped WSP archive bounds")
        dense={};sparse={};shapes={};nnz=0
        with np.load(BytesIO(blob),allow_pickle=False) as data:
            if set(data.files)!=arrays:raise ContractError("looped WSP arrays")
            for k in KEYS:
                sh=data[k+".shape"]
                if sh.ndim!=1 or not 1<=sh.size<=2 or sh.dtype.kind not in "iu" or np.any(sh<1):
                    raise ContractError("looped WSP shape")
                shapes[k]=tuple(int(v) for v in sh)
            _check_shapes(shapes)
            for k in KEYS:
                sh=shapes[k];idx=data[k+".idx"];val=data[k+".val"]
                if (idx.ndim!=1 or val.ndim!=1 or idx.shape!=val.shape or idx.dtype.kind not in "iu"
                    or val.dtype.kind!="f" or np.any(idx<0) or np.any(idx>=math.prod(sh))
                    or len(np.unique(idx))!=len(idx) or not np.isfinite(val).all()):
                    raise ContractError("looped WSP sparse entries")
                idx=idx.astype(np.int64);val=val.astype(np.float64);nnz+=len(idx)
                if k.startswith("emb.") or len(sh)==1:
                    a=np.zeros(math.prod(sh),dtype=np.float64);a[idx]=val;a=a.reshape(sh);a.flags.writeable=False;dense[k]=a
                else:
                    matrix=SparseMatrix(sh,idx,val)
                    for a in (matrix.rows,matrix.values,matrix.columns,matrix.starts):a.flags.writeable=False
                    sparse[k]=matrix
        self._dense=dense;self._sparse=sparse;self._shapes=shapes
        self.provenance={"revision":REVISION,"weights_sha256":hashlib.sha256(blob).hexdigest(),
            "weights_blob_sha1":PINS["weights/networks/parity.npz"][0],
            "config_sha256":hashlib.sha256(pinned_file(root,"weights/networks/parity.json")).hexdigest(),
            "logical_parameters":sum(math.prod(v) for v in shapes.values()),"stored_nonzero_entries":nnz,
            "precision":"float64","scope":"isolated published parity core"}
        self._weight_hash=self._hash_weights()

    def _hash_weights(self):
        h=hashlib.sha256()
        for k,a in sorted(self._dense.items()):
            h.update(k.encode());h.update(a.tobytes())
        for k,a in sorted(self._sparse.items()):
            h.update(k.encode())
            for v in (a.rows,a.values,a.columns,a.starts):h.update(v.tobytes())
        return h.hexdigest()

    def forward(self,tokens,*,loops=None):
        if (type(tokens) not in (list,tuple) or not 2<=len(tokens)<=MAX_BITS+1
            or tokens[0]!=2 or any(type(t) is not int or t not in (0,1) for t in tokens[1:])
            or type(tokens[0]) is not int):
            raise ContractError("looped WSP numeric input")
        n=len(tokens);R=n-1 if loops is None else loops
        if type(R) is not int or not 0<=R<=MAX_LOOPS or R*n*(n+1)//2>MAX_ATTENTION_PAIRS:
            raise ContractError("looped WSP recurrence budget")
        if self._hash_weights()!=self._weight_hash:raise ContractError("looped WSP weight changed")
        # Cache each loop's prior K/V separately. Earlier rows never see
        # future tokens. Same sparse accumulation and softmax as reference.
        keys=np.empty((R,n,2),dtype=np.float64);values=np.empty_like(keys)
        d=self._dense;s=self._sparse
        for pos,t in enumerate(tokens):
            h=d["emb.tok"][t:t+1].copy()+d["emb.pos"][pos:pos+1]
            for r in range(R):
                q=s["L0.Wq"].multiply(h);keys[r,pos]=s["L0.Wk"].multiply(h)[0]
                values[r,pos]=s["L0.Wv"].multiply(h)[0]
                scores=q@keys[r,:pos+1].T/np.sqrt(2)
                e=np.exp(scores-scores.max(axis=-1,keepdims=True));a=e/e.sum(axis=-1,keepdims=True)
                h=h+s["L0.Wo"].multiply(a@values[r,:pos+1])
                h=h+s["L0.W2"].multiply(np.maximum(s["L0.W1"].multiply(h)+d["L0.b1"],0.0))+d["L0.b2"]
                if not np.isfinite(h).all():raise ContractError("looped WSP nonfinite state")
        logits=s["out.W"].multiply(h)+d["out.b"]
        if not np.isfinite(logits).all() or self._hash_weights()!=self._weight_hash:
            raise ContractError("looped WSP result integrity")
        return {"logits":logits[0].copy(),"id":int(np.argmax(logits[0])),"loops":R,
                "tokens":n,"block_calls":n*R,"attention_pairs":R*n*(n+1)//2,
                "weights_sha256":self.provenance["weights_sha256"]}
