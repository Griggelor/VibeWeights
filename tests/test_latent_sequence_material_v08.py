import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adaptive_latent import AdaptiveLatentExpert
from vibeweights.latent_sequence_port import reader_pin,collect_sequence
from vibeweights.latent_sequence_material import save,load,birth

def test_independent_reader_birth_checkpoint_and_exact_scope(tmp_path):
    p=AdaptiveLatentExpert('p',4,width=3);c=AdaptiveLatentExpert('c',4,width=3)
    h,r=birth(p,space='aligned-v1',rank=2,operator='neutral',seed=584)
    repeat,rr=birth(p,space='aligned-v1',rank=2,operator='neutral',seed=584)
    assert r==rr and reader_pin(h)==reader_pin(repeat)
    prior=reader_pin(h);opts=dict(space='aligned-v1',rank=2,donor=h,donor_core=p,
        donor_space='aligned-v1',expected_donor_sha256=prior)
    clone,cr=birth(c,operator='clone',**opts)
    assert cr['record']['inherited_observations']==0 and reader_pin(clone)!=prior
    assert all(torch.equal(v,clone.state_dict()[k]) and v.data_ptr()!=clone.state_dict()[k].data_ptr()
        for k,v in h.state_dict().items())
    delta={k:torch.zeros_like(v) for k,v in h.state_dict().items()}
    delta['position'][0]=.125
    changed,mr=birth(c,operator='perturb',delta=delta,**opts)
    assert torch.equal(changed.position,h.position+delta['position']) and reader_pin(h)==prior
    f=tmp_path/'reader.zip';digest=save(f,c,changed,space='aligned-v1',evidence_sha256='a'*64)
    cold,meta=load(f,c,space='aligned-v1',expected_sha256=digest,evidence_sha256='a'*64)
    assert reader_pin(cold)==reader_pin(changed) and not meta['history_included'] and not meta['admission']
    s=torch.randn(1,3,4);t=torch.randn(1,4)
    a,ar=collect_sequence([c],{'c':changed},s,t);b,br=collect_sequence([c],{'c':cold},s,t)
    assert torch.equal(a,b) and ar==br
    with torch.no_grad():cold.position.add_(1.)
    assert reader_pin(cold)!=reader_pin(changed) and reader_pin(h)==prior
    with pytest.raises(ContractError,match='core/space'):
        load(f,c,space='other',expected_sha256=digest,evidence_sha256='a'*64)
    with pytest.raises(ContractError,match='compatible reader donor'):
        birth(c,operator='clone',**{**opts,'expected_donor_sha256':'0'*64})
    with pytest.raises(ContractError,match='distinct compatible'):
        birth(c,operator='clone',**{**opts,'space':'other'})
    with pytest.raises(ContractError,match='perturbation budget'):
        birth(c,operator='perturb',delta={k:torch.ones_like(v) for k,v in delta.items()},**opts)
