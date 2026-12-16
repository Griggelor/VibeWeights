import sys
from pathlib import Path
import pytest,torch
from safetensors.torch import save
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from vibeweights.native_full_material import tensor_sha
from review_context_contrast_basis import verify_bases,sha,review,WORLD,TRAIN_OTHER,MODES,PATTERNS

def test_exact_saved_basis_material_and_independence():
    a=torch.eye(8)[:4]/2;b=torch.eye(8)[4:]/2
    bases=dict(zip(MODES,(a,b),strict=True));raw=save(bases);pins={k:tensor_sha(v) for k,v in bases.items()}
    g=dict(contract='practice-context-contrast-basis-v1',rank=4,required_contrast_directions=2,
        remaining_aligned_directions=2,first_answer_position_only=True,held_activation_used=False,
        aligned_sha256=pins[MODES[0]],contrast_sha256=pins[MODES[1]],
        pairs=[dict(scope=s,practice_pair=['conditional-'+s+'-'+p for p in PATTERNS],
            first_target_activation_sha256=['a'*64,'b'*64],difference_norm=1.,cosine=.1,
            aligned_capture=0.,contrast_capture=1.) for s in (WORLD,TRAIN_OTHER)])
    r=dict(basis_file_sha256=sha(raw),basis_sha256=pins,basis_geometry=g)
    assert verify_bases(raw,r)
    with pytest.raises(ContractError,match='exact saved original basis file'):
        verify_bases(raw+b'x',r)
    bad=b.clone();bad[1]=bad[0];bad_raw=save({MODES[0]:a,MODES[1]:bad})
    bad_pin=tensor_sha(bad)
    corrupt={**r,'basis_file_sha256':sha(bad_raw),'basis_sha256':{**pins,MODES[1]:bad_pin},
        'basis_geometry':{**g,'contrast_sha256':bad_pin}}
    with pytest.raises(ContractError,match='near-orthonormal'):
        verify_bases(bad_raw,corrupt)
    with pytest.raises(ContractError,match='both completed original worlds'):
        review({PATTERNS[0]:{}})
