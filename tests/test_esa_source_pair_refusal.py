import sys,json
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_esa_source_pair_refusal import check_refusal

def test_blocked_pair_cannot_emit_material(tmp_path):
    r={t:{"qualified":False} for t in ("capsule","lantern")}
    expected={"status":"SOURCE_BLOCKED","records":r,"admission":False}
    for k in ("audit","prepare"):
        d=tmp_path/k;d.mkdir()
        (d/"refusal.json").write_text(json.dumps({**expected,**({"native_semantic_evidence":False} if k=="audit" else {})}))
    assert check_refusal(tmp_path,r)==expected
    (tmp_path/"prepare"/"snapshots.safetensors").write_bytes(b"unexpected")
    with pytest.raises(ValueError):check_refusal(tmp_path,r)
