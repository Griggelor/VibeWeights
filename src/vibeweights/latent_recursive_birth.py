"""Optional independent birth operators for all four experimental loop heads.

These create new numerical material, not observations. Neither a trained
donor nor inherited material is mandatory for technical expert birth.
The parent core and head are pinned but never mutated by these operators.
"""
import math
import torch
from .adaptive_latent import AdaptiveLatentExpert
from .latent_local_depth import LatentDepthHead,core_pin,pin,require,tensor_sha
from .latent_group_depth import GroupDepthHead
from .latent_global_reflection import ReflectionHead
from .latent_intergroup_learning import ConsentHead
from .environment import identifier

CONTRACT='recursive-head-birth-v1'
MAX_DELTA_NORM=.25

def new_head(core,kind,scope,role):
    require(type(core) is AdaptiveLatentExpert,'exact recursive head core')
    if kind=='private':
        require(scope is None and role is None,'unscoped private depth head')
        return LatentDepthHead(core)
    if kind=='group':
        require(scope is None and role is None,'unscoped group depth head')
        return GroupDepthHead(core)
    if kind=='reflection':
        require(role is None,'reflection has no consent role')
        return ReflectionHead(identifier(scope),core)
    if kind=='consent':
        return ConsentHead(identifier(scope),core,role)
    require(False,'known recursive head kind')

KINDS={'private':LatentDepthHead,'group':GroupDepthHead,'reflection':ReflectionHead,'consent':ConsentHead}

def describe(h):
    return dict(owner=h.owner,core_sha256=h.core_sha256,revision=h.revision,head_sha256=h.sha256,
        weights_sha256=tensor_sha(h.weights),scope=getattr(h,'group',None),role=getattr(h,'role',None))

def birth(child,*,kind,operator,scope=None,role=None,donor=None,donor_core=None,
          expected_donor_sha256=None,delta=None):
    require(kind in KINDS and operator in ('neutral','clone','perturb'),'recursive head birth operator')
    h=new_head(child,kind,scope,role)
    source=None;change=None
    if operator=='neutral':
        require(donor is None and donor_core is None and expected_donor_sha256 is None and delta is None,
                'neutral birth has no donor')
    else:
        require(type(donor) is KINDS[kind] and type(donor_core) is AdaptiveLatentExpert
            and child is not donor_core and child.id!=donor_core.id,
            'independent donor and child identities')
        donor.assert_live(donor_core)
        require(donor.sha256==expected_donor_sha256 and donor.weights.shape==h.weights.shape
            and getattr(donor,'role',None)==role,'exact compatible donor head')
        source=describe(donor)
        w=donor.weights.detach().clone()
        if operator=='clone':
            require(delta is None,'clone cannot change material')
        else:
            require(type(delta) is list and len(delta)==w.numel()
                and all(type(v) in (float,int) and math.isfinite(v) for v in delta),
                'bounded recursive head perturbation')
            d=torch.tensor(delta,dtype=torch.float32)
            require(bool(torch.isfinite(d).all()) and float(d.double().norm())<=MAX_DELTA_NORM,
                'experimental recursive head delta budget')
            w=w+d;change=d.tolist()
        require(bool(torch.isfinite(w).all()),'finite recursive child material')
        h.weights=w.detach().clone();h.sha256=h.identity()
        donor.assert_live(donor_core)
        require(describe(donor)==source,'unchanged donor material')
    h.assert_live(child)
    require(h.revision==0,'new head has no local learning history')
    record=dict(contract=CONTRACT,kind=kind,operator=operator,donor=source,child=describe(h),
        delta=change,child_weights=h.weights.tolist(),inherited_observations=0,admission=False)
    return h,dict(record=record,sha256=pin(record))

def restore(child,envelope,*,expected_sha256,donor=None,donor_core=None):
    require(type(envelope) is dict and set(envelope)=={'record','sha256'}
        and envelope['sha256']==expected_sha256 and pin(envelope['record'])==expected_sha256,
        'exact recursive birth receipt')
    r=envelope['record']
    require(type(r) is dict and set(r)=={'contract','kind','operator','donor','child','delta',
        'child_weights','inherited_observations','admission'} and r['contract']==CONTRACT
        and r['inherited_observations']==0 and r['admission'] is False,
        'recursive birth receipt schema')
    expected=None if r['donor'] is None else r['donor']['head_sha256']
    h,recomputed=birth(child,kind=r['kind'],operator=r['operator'],scope=r['child']['scope'],
        role=r['child']['role'],donor=donor,donor_core=donor_core,
        expected_donor_sha256=expected,delta=r['delta'])
    require(recomputed==envelope,'exact independent recursive birth reconstruction')
    return h
