"""Frozen contextual language perception for the existing local social heads.

This is a bounded experimental shared stimulus, not a router or an answer
generator. The native latent space is not asserted to be universal. No
expert IDs, reference answers, oracle, family labels or learning updates
are inputs to the encoder. All owner-specific decisions remain local.
"""
import hashlib
from pathlib import Path
import torch
from .dialogue_learning import pin,require
from .native_full_material import restore_native,state_sha,tensor_sha
from .social_native_text import POLICY,question

CONTRACT='native-contextual-perception-v1'
WIDTH=32
LIMIT=256
PROJECTION_DOMAIN=b'vibeweights-dev510-fixed-sign-projection-v1'

def projection(hidden):
    require(type(hidden) is int and WIDTH<=hidden<=8192,'bounded contextual width')
    # Fixed independent signs; no fitted data or task labels.
    raw=hashlib.shake_256(PROJECTION_DOMAIN+str(hidden).encode()).digest(hidden*WIDTH)
    return torch.tensor([1. if x&1 else -1. for x in raw],dtype=torch.float32).reshape(WIDTH,hidden)/(hidden**.5)

def project(last,p):
    require(isinstance(last,torch.Tensor) and last.ndim==3 and last.shape[0]==1
            and 1<=last.shape[1]<=LIMIT and last.shape[2]==p.shape[1]
            and p.shape[0]==WIDTH and last.device.type=='cpu' and p.device.type=='cpu',
            'bounded contextual state')
    h=last.detach().float().mean(dim=1)[0]
    h=h-h.mean()
    require(bool(torch.isfinite(h).all()) and float(h.norm())>0,'nondegenerate contextual state')
    z=p@h
    require(bool(torch.isfinite(z).all()) and float(z.norm())>0,'nondegenerate projected stimulus')
    # Conservative roundoff margin matches the existing unit impulse bound.
    return (z/z.norm()*.999999).tolist()

class FrozenNativePerception:
    """Owned full native material, restored once for an explicit experiment."""
    def __init__(self,root,expected):
        self.root=Path(root)
        self.model,self.tokenizer,m=restore_native(self.root,expected)
        self.state=m['state_sha256']
        self.manifest=expected
        self._projection=projection(int(self.model.config.hidden_size))
        self.projection_sha256=tensor_sha(self._projection)
        self.source_sha256=pin(dict(contract=CONTRACT,manifest=self.manifest,state=self.state,
            projection=self.projection_sha256,width=WIDTH,token_limit=LIMIT,
            pooling='centered-mean-last-native-hidden-state',input='raw-question-no-chat-template'))
    def encode(self,text):
        question(text)
        require(state_sha(self.model)==self.state and tensor_sha(self._projection)==self.projection_sha256,
                'exact frozen perception state')
        x=self.tokenizer(text,add_special_tokens=True,return_tensors='pt',truncation=False)
        ids=x['input_ids'];mask=x['attention_mask']
        require(ids.device.type=='cpu' and ids.shape[0]==1 and 0<ids.shape[1]<=LIMIT
                and bool(torch.all(mask==1)),'bounded untruncated language perception')
        with torch.inference_mode():
            hidden=self.model.base_model(input_ids=ids,attention_mask=mask,use_cache=False,return_dict=True).last_hidden_state
            z=project(hidden,self._projection)
        require(state_sha(self.model)==self.state,'frozen perception unchanged')
        return dict(contract=CONTRACT,source_sha256=self.source_sha256,question_sha256=pin(text),
                    prefix_sha256=tensor_sha(ids),input_tokens=ids.shape[1],hidden_sha256=tensor_sha(hidden),
                    impulse=z,impulse_sha256=pin(z),native_contextual_forwards=1)

def run_text(pop,encoder,session,episode,text,oracle,*,oracle_id,text_budget,learn=True,recall=True,
             all_active=False,shots=0,seed=0):
    """Derive, rather than accept, the impulse on this opt-in host path.

    The low-level experimental SocialPopulation.run remains available for
    controlled fixtures; this wrapper is not a global enforcement boundary.
    No expected answer, family or oracle is exposed to perception.
    """
    require(type(encoder) in (FrozenNativePerception,CalibratedNativePerception) and pop.credit_policy==POLICY
            and pop.width==WIDTH and pop.impulse_source_sha256==encoder.source_sha256,
            'exact text perception population binding')
    evidence=encoder.encode(text)
    result=pop.run(session,episode,evidence['impulse'],text,oracle,oracle_id=oracle_id,text_budget=text_budget,
                   learn=learn,recall=recall,all_active=all_active,shots=shots,seed=seed)
    require(result['impulse']==evidence['impulse'] and result['payload']==text,
            'exact perception and social episode binding')
    return dict(perception=evidence,social=result,perception_sha256=pin(evidence))


CALIBRATED='native-contextual-residual-perception-v1'
# Fixed unrelated neutral text, no task-family labels, held questions,
# owner identities, target outcomes or reference answer information.
CALIBRATION=(
    'A breeze moved the curtains in an empty room.',
    'The parcel arrived shortly before lunch.',
    'Several musicians rehearsed in a large hall.',
    'The path curved around a small garden.',
    'An envelope was placed beside a notebook.',
    'The windows were opened early in the morning.',
    'A visitor waited quietly near the entrance.',
    'A lamp illuminated the corner of the room.',
    'The bread was wrapped in a paper bag.',
    'A train departed from the platform.',
    'A wooden chair stood next to a shelf.',
    'Clouds gathered above the distant hills.',
)
def centroid(vectors):
    x=torch.tensor(vectors,dtype=torch.float64)
    require(x.ndim==2 and x.shape==(len(CALIBRATION),WIDTH)
            and bool(torch.isfinite(x).all()) and bool((x.norm(dim=1)<=1.000001).all()),
            'exact bounded calibration vector cohort')
    return x.mean(dim=0).tolist()

def residual(impulse,center):
    x=torch.tensor(impulse,dtype=torch.float64);m=torch.tensor(center,dtype=torch.float64)
    require(x.shape==m.shape==(WIDTH,) and bool(torch.isfinite(x).all())
            and bool(torch.isfinite(m).all()) and float(x.norm())<=1.000001
            and float(m.norm())<=1.000001,'bounded native residual inputs')
    z=x-m
    require(float(z.norm())>1e-8,'nondegenerate native residual')
    return (z/z.norm()*.999999).tolist()

class CalibratedNativePerception:
    """Fixed unlabeled reference centroid; no fitted expert or answer labels."""
    def __init__(self,root,expected):
        self.base=FrozenNativePerception(root,expected)
        self.calibration=[self.base.encode(q) for q in CALIBRATION]
        self.center=centroid([v['impulse'] for v in self.calibration])
        self.calibration_sha256=pin(self.calibration)
        self.center_sha256=pin(self.center)
        self.source_sha256=pin(dict(contract=CALIBRATED,base=self.base.source_sha256,
             calibration_text_sha256=pin(CALIBRATION),calibration_sha256=self.calibration_sha256,
             center_sha256=self.center_sha256,width=WIDTH,rule='subtract-fixed-centroid-and-renormalize'))
    def encode(self,text):
        require(pin(self.center)==self.center_sha256 and pin(self.calibration)==self.calibration_sha256
                and self.center==centroid([v['impulse'] for v in self.calibration]),
                'immutable calibrated native perception')
        raw=self.base.encode(text)
        z=residual(raw['impulse'],self.center)
        return dict(contract=CALIBRATED,source_sha256=self.source_sha256,question_sha256=pin(text),
                    raw=raw,calibration_sha256=self.calibration_sha256,center_sha256=self.center_sha256,
                    impulse=z,impulse_sha256=pin(z),native_contextual_forwards=1)
