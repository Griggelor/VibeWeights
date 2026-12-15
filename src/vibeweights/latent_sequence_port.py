"""Owner-local trainable view of an explicitly compatible native sequence.

No task parser, answer tokens, labels or centralized selection. The bounded
reader observes the whole offered aligned sequence and current target, and
returns one locally weighted source view to the existing recurrent core.
The source tensor and target are frozen; only reader and local expert may
receive training gradients via an explicit source_grad call.
"""
import math
import torch
from torch import nn
from .adaptive_latent import AdaptiveLatentExpert,collect_latent
from .latent_local_depth import require,tensor_sha,pin

CONTRACT='aligned-owner-sequence-view-v1'

class SequenceReader(nn.Module):
    def __init__(self,owner,dim,rank=32):
        super().__init__()
        from .environment import identifier
        self.owner=identifier(owner)
        require(type(dim) is int and 1<=dim<=2048 and type(rank) is int and 1<=rank<=128,
            'bounded sequence reader shape')
        self.dim=dim;self.rank=rank
        self.key=nn.Linear(dim,rank,bias=False);self.query=nn.Linear(dim,rank,bias=False)
        self.position=nn.Parameter(torch.zeros(2,dtype=torch.float32))

    def forward(self,sequence,target):
        require(isinstance(sequence,torch.Tensor) and isinstance(target,torch.Tensor)
            and sequence.ndim==3 and target.ndim==2 and sequence.shape[0]==target.shape[0]
            and 1<=sequence.shape[0]<=256 and 1<=sequence.shape[1]<=256
            and sequence.shape[-1]==target.shape[-1]==self.dim
            and sequence.dtype==target.dtype==self.key.weight.dtype==torch.float32
            and sequence.device==target.device==self.key.weight.device
            and bool(torch.isfinite(sequence).all()) and bool(torch.isfinite(target).all()),
            'bounded aligned source sequence')
        s=sequence.detach();t=target.detach()
        def rms(x):return x/x.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()
        key=self.key(rms(s));query=self.query(rms(t))
        pos=torch.linspace(-1.,1.,s.shape[1],dtype=s.dtype,device=s.device)
        logits=(key*query[:,None,:]).sum(-1)/math.sqrt(self.rank)+self.position[0]*pos+self.position[1]*pos.square()
        weights=logits.softmax(-1)
        view=(weights[:,:,None]*s).sum(1)
        require(bool(torch.isfinite(view).all()) and bool(torch.isfinite(weights).all()),'finite local sequence view')
        return view,weights

def reader_pin(reader):
    require(type(reader) is SequenceReader,'exact sequence reader material')
    state=reader.state_dict()
    require(set(state)=={'key.weight','query.weight','position'}
        and state['key.weight'].shape==state['query.weight'].shape==(reader.rank,reader.dim)
        and state['position'].shape==(2,)
        and all(v.dtype==torch.float32 and bool(torch.isfinite(v).all()) for v in state.values()),
        'finite sequence reader material')
    return pin(dict(contract=CONTRACT,owner=reader.owner,dim=reader.dim,rank=reader.rank,
        tensors={k:tensor_sha(v) for k,v in sorted(state.items())}))

@torch.no_grad()
def collect_sequence(experts,readers,sequence,target,*,max_fraction=.25,depth_heads=None,max_private_steps=None):
    es=tuple(experts)
    require(1<=len(es)<=64 and all(type(e) is AdaptiveLatentExpert for e in es)
        and len({e.id for e in es})==len(es) and type(readers) is dict
        and set(readers)=={e.id for e in es},'exact owner-local sequence readers')
    require(isinstance(sequence,torch.Tensor) and sequence.ndim==3 and sequence.shape[0]==1
        and isinstance(target,torch.Tensor) and target.shape==(1,sequence.shape[-1]),'single aligned group sequence')
    views={};rows={}
    for e in sorted(es,key=lambda v:v.id):
        reader=readers[e.id]
        require(type(reader) is SequenceReader and reader.owner==e.id and reader.dim==e.dim,
            'reader belongs to exact local owner')
        view,weights=reader(sequence,target)
        views[e.id]=view
        rows[e.id]=dict(view_sha256=tensor_sha(view),attention_sha256=tensor_sha(weights),
            token_count=sequence.shape[1],peak_position=int(weights[0].argmax()))
    delta,receipt=collect_latent(es,sequence[:,-1,:],target,max_fraction=max_fraction,
        depth_heads=depth_heads,max_private_steps=max_private_steps,source_views=views)
    require(receipt['source_views_sha256']=={k:v['view_sha256'] for k,v in rows.items()},'exact consumed local source views')
    receipt['sequence_reception']=dict(contract=CONTRACT,source_sha256=tensor_sha(sequence),owners=rows,
        local_views_only=True,learned_peer_alignment=False,semantic_verification=False,release_authorized=False)
    return delta,receipt
