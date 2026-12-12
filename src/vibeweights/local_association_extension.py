"""Independent local associative blocks with conservative collision handling.

No central expert selection, no text matching, no host slot at inference.
Two independently calibrated blocks; both accepting is a local conflict.
Original block values and addressing are never modified by extension.
"""
import torch
from torch import nn
from .abi import ContractError
from .native_span_association import NativeSpanAssociation

class LocalAssociationExtension(nn.Module):
    def __init__(self,parent,addition):
        super().__init__()
        if (type(parent) is not NativeSpanAssociation or type(addition) is not NativeSpanAssociation
                or parent is addition or parent.dim!=addition.dim or parent.max_fraction!=addition.max_fraction
                or parent.slots+addition.slots>64 or parent.training
                or any(p.requires_grad for p in parent.parameters())
                or parent.keys.device!=addition.keys.device):
            raise ContractError('local association extension binding')
        self.parent=parent;self.addition=addition
        self.dim=parent.dim;self.max_fraction=parent.max_fraction
        self.slots=parent.slots+addition.slots

    @torch.no_grad()
    def address(self,prefix):
        if self.parent.training or any(p.requires_grad for p in self.parent.parameters()):
            raise ContractError('extension parent training state')
        old=self.parent.scores(prefix).softmax(-1)
        new=self.addition.scores(prefix).softmax(-1)
        oi=old.argmax(-1);ni=new.argmax(-1)
        a=oi!=self.parent.slots;b=ni!=self.addition.slots
        # 0 = neither; 1 = old only; 2 = new only; 3 = collision.
        route=a.long()+2*b.long()
        slot=torch.where(route==1,oi,torch.where(route==2,ni+self.parent.slots,
                         torch.full_like(oi,self.slots)))
        return old,new,route,slot

    def residual(self,prefix,target,*,first_position):
        old,new,route,slot=self.address(prefix)
        a=self.parent.residual(old,target,first_position=first_position)
        b=self.addition.residual(new,target,first_position=first_position)
        zero=torch.zeros_like(a)
        delta=torch.where((route==1)[:,None,None],a,torch.where((route==2)[:,None,None],b,zero))
        return delta,route,slot
