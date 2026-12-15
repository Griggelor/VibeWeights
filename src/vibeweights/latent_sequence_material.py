"""Independent owner-local reader material, using existing checkpoint transport.

Technical birth/snapshot is not evidence of learned competence or admission.
A compatible declared source space is required for clone/perturb; shape alone
does not establish semantic alignment. No experience history is copied.
"""
import torch
from safetensors.torch import save as encode,load as decode
from .adaptive_latent import AdaptiveLatentExpert
from .latent_sequence_port import SequenceReader,reader_pin
from .latent_local_depth import core_pin,pin,require,tensor_sha
from .environment import identifier
from .evolution_checkpoint import write_checkpoint,read_checkpoint

CONTRACT='owner-sequence-reader-material-v1'
LIMIT=16*1024**2
DELTA_NORM=.25

def description(core,reader,space):
    identifier(space)
    require(type(core) is AdaptiveLatentExpert and type(reader) is SequenceReader
        and core.id==reader.owner and core.dim==reader.dim
        and core.input.weight.device.type=='cpu' and reader.key.weight.device.type=='cpu',
        'exact CPU reader/core/space binding')
    return dict(owner=core.id,core_sha256=core_pin(core),reader_sha256=reader_pin(reader),
        dim=reader.dim,rank=reader.rank,space=space)

def digest_ok(value):
    return type(value) is str and len(value)==64 and all(c in '0123456789abcdef' for c in value)

def save(path,core,reader,*,space,evidence_sha256):
    require(digest_ok(evidence_sha256),'exact external evidence pin')
    d=description(core,reader,space)
    raw=encode({k:v.detach().contiguous().cpu() for k,v in reader.state_dict().items()})
    require(len(raw)<=LIMIT//2,'bounded reader material')
    return write_checkpoint(path,{'reader.safetensors':raw},dict(contract=CONTRACT,
        material=d,evidence_sha256=evidence_sha256,history_included=False,admission=False))

def load(path,core,*,space,expected_sha256,evidence_sha256):
    identifier(space);require(digest_ok(evidence_sha256),'exact external evidence pin')
    manifest,files=read_checkpoint(path,expected_sha256=expected_sha256,limit=LIMIT)
    m=manifest['metadata']
    require(set(files)=={'reader.safetensors'} and set(m)=={'contract','material','evidence_sha256','history_included','admission'}
        and m['contract']==CONTRACT and m['evidence_sha256']==evidence_sha256
        and m['history_included'] is False and m['admission'] is False,'exact reader archive contract')
    d=m['material']
    require(type(core) is AdaptiveLatentExpert and type(d) is dict
        and set(d)=={'owner','core_sha256','reader_sha256','dim','rank','space'}
        and d['owner']==core.id and d['core_sha256']==core_pin(core)
        and d['dim']==core.dim and d['space']==space,'exact reader archive core/space')
    with torch.random.fork_rng(devices=[]):
        reader=SequenceReader(core.id,core.dim,rank=d['rank'])
    try:state=decode(files['reader.safetensors'])
    except Exception as exc:
        from .abi import ContractError
        raise ContractError('reader tensor archive') from exc
    template=reader.state_dict()
    require(set(state)==set(template) and all(v.shape==template[k].shape and v.dtype==torch.float32
        and bool(torch.isfinite(v).all()) for k,v in state.items()),'exact reader tensor shape')
    reader.load_state_dict(state,strict=True);reader.eval().requires_grad_(False)
    require(description(core,reader,space)==d,'exact reconstructed reader material')
    return reader,m

def birth(child,*,space,rank,operator,seed=None,donor=None,donor_core=None,donor_space=None,
          expected_donor_sha256=None,delta=None):
    identifier(space)
    require(type(child) is AdaptiveLatentExpert and operator in ('neutral','clone','perturb'),
        'recursive reader birth contract')
    old=None;changes=None
    if operator=='neutral':
        require(type(seed) is int and 0<=seed<=2**32-1
            and all(v is None for v in (donor,donor_core,donor_space,expected_donor_sha256,delta)),
            'independent seeded reader birth')
    else:
        require(seed is None and type(donor_core) is AdaptiveLatentExpert and donor_core.id!=child.id
            and donor_space==space,'distinct compatible reader donor')
        old=description(donor_core,donor,donor_space)
        require(old['reader_sha256']==expected_donor_sha256 and old['dim']==child.dim and old['rank']==rank,
            'exact compatible reader donor')
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed if operator=='neutral' else 0)
        h=SequenceReader(child.id,child.dim,rank=rank)
    if old is not None:
        state={k:v.detach().clone() for k,v in donor.state_dict().items()}
        if operator=='clone':require(delta is None,'clone cannot change reader material')
        else:
            require(type(delta) is dict and set(delta)==set(state)
                and all(isinstance(v,torch.Tensor) and v.shape==state[k].shape and v.dtype==torch.float32
                    and v.device.type=='cpu' and bool(torch.isfinite(v).all()) for k,v in delta.items()),
                'exact reader perturbation shape')
            norm=sum(float(v.detach().double().square().sum()) for v in delta.values())**.5
            require(norm<=DELTA_NORM,'reader perturbation budget')
            changes={k:tensor_sha(v) for k,v in sorted(delta.items())}
            state={k:v+delta[k].detach() for k,v in state.items()}
        h.load_state_dict(state,strict=True)
        require(description(donor_core,donor,donor_space)==old,'unchanged reader donor')
    h.eval().requires_grad_(False)
    record=dict(contract=CONTRACT,operator=operator,seed=seed,donor=old,delta_sha256=changes,
        child=description(child,h,space),inherited_observations=0,admission=False)
    return h,dict(record=record,sha256=pin(record))
