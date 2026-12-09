import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.evolution_checkpoint import write_checkpoint
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_archive_bundle import CONTRACT,DBS,COHORT,_names,_unpack_bundle,stage_archive_bundle


def test_portable_exact_members_and_external_pin(tmp_path):
    p=tmp_path/"archive.zip";data=[{"family":"f","payload":[98,i]} for i in range(8)]
    m={"contract":CONTRACT,"session":"s","materials":[],"dataset_sha256":_hash(data)}
    files={**dict.fromkeys(DBS,b"not a database"),COHORT:json.dumps(data).encode()}
    sha=write_checkpoint(p,files,m)
    assert _unpack_bundle(p,sha)[2]==data
    with pytest.raises(ContractError,match="digest"):_unpack_bundle(p,"0"*64)
    with pytest.raises(ContractError):stage_archive_bundle(p,sha,tmp_path/"bad",oracle_factory=lambda p:lambda x:(False,0.))
    assert not (tmp_path/"bad").exists()
    extra=tmp_path/"extra.zip";pin=write_checkpoint(extra,{**files,"extra":b"x"},m)
    with pytest.raises(ContractError,match="exact members"):_unpack_bundle(extra,pin)


def test_portable_material_paths_deduplicate_shared_pinned_sources():
    rows=[{"kind":"graph","root":"graph"},{"kind":"receiver","root":"wsp","bridge_root":"a"},
          {"kind":"receiver","root":"wsp","bridge_root":"b"}]
    names=_names(rows)
    assert len(names)==9 and "material/wsp/weights/networks/parity.npz" in names
