import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.serial_variation_acquisition import _teacher,AcquiredVariation
from vibeweights.qwen3_fragments import _hash


def test_teacher_requires_exact_pinned_balanced_cohort_before_encoding():
    with pytest.raises(ContractError,match="pinned teacher cohort"):
        _teacher([],_hash([]),set())
    rows=[{"payload":[2,0,1,0],"expected":0}]*48
    with pytest.raises(ContractError,match="pinned teacher cohort"):
        _teacher(rows,"0"*64,set())
    with pytest.raises(ContractError,match="structural overlap"):
        _teacher(rows,_hash(rows),set())


def test_unsupported_experimental_transport_abstains_without_material_access():
    child=AcquiredVariation.__new__(AcquiredVariation)
    assert child.predict([98,1]) is None


def test_evaluation_receiver_copy_requires_only_pinned_runtime_material(tmp_path,monkeypatch):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    try:
        import probe_graph_serial_variation_acquisition as p
        root=tmp_path/"source";root.mkdir();out=tmp_path/"target"
        row={"root":"wsp","bridge_root":"bridge"}
        expected=["wsp/"+n for n in ("weights/networks/parity.json","weights/networks/parity.npz","LICENSE")]
        expected+=["bridge/manifest.json","bridge/weights.safetensors"]
        for rel in expected:
            f=root/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(rel)
        checks=[]
        monkeypatch.setattr(p,"archived_descriptor",lambda root,row: checks.append(root))
        monkeypatch.setattr(p,"pinned_file",lambda root,name:(root/name).read_bytes())
        copied=set();p.copy_receiver_material(root,out,row,copied)
        assert copied==set(expected) and not (out/"wsp/weights/run.py").exists()
        assert all((root/rel).read_bytes()==(out/rel).read_bytes() for rel in expected)
        assert checks==[root,out.resolve()]
        (out/expected[0]).write_text("corrupted")
        with pytest.raises(ContractError,match="receiver copy pin"):
            p.copy_receiver_material(root,out,row,copied)
    finally:sys.path.pop(0)
