"""New disjoint text vocabulary, fixed pooling diagnostic, no anchor translation."""
import torch
from .abi import ContractError
from .semantic_transfer_protocol import generate_with,generate
from .fragment_adapters import pool_latent
from .qwen3_fragments import _hash
SEED=157001
VOCAB=("apple","book","chair","desk","ear","fan","garden","hill","ink","jug","key","lamp","moon","nest","oar","pear")
LEXICAL=("arrow","basket","clock","door","engine","flag","grape","house","iron","jacket","knife","leaf")
ANCHORS=("ant","bell","cloud","dog","eye","frog","goat","hand","ice","jet","koala","lemon")
MODES=("mean","last","position")
def fixtures():
    old=generate()
    if _hash(old)!="3ec84b5973b3cb5b79ef62fb676fd49f14b3b1cf2beffae0dbc1f3cc1d846a49":
        raise ContractError("dev156 fixture pin")
    data=generate_with(SEED,VOCAB,LEXICAL,ANCHORS)
    if {r["text"] for r in old["rows"]}&{r["text"] for r in data["rows"]}:
        raise ContractError("receiver text overlap")
    if {r["pair_id"] for r in old["rows"]}&{r["pair_id"] for r in data["rows"]}:
        raise ContractError("receiver pair overlap")
    return data

def views(h):
    # No parsing, query boundary, label, or semantic entity extraction.
    # Three fixed contiguous token bins, normalized individually.
    if not isinstance(h,torch.Tensor) or h.ndim!=3 or h.shape[0]!=1 or h.shape[1]<3:
        raise ContractError("receiver diagnostic shape")
    chunks=torch.tensor_split(h,3,dim=1)
    return {"mean":pool_latent(h,"token-l2-mean-v1"),
            "last":pool_latent(h,"last-l2-v1"),
            "position":torch.cat([pool_latent(c,"token-l2-mean-v1") for c in chunks])/(3**.5)}
