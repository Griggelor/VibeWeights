import zipfile
import pytest
from vibeweights.abi import ContractError
from vibeweights.evolution_checkpoint import digest,read_checkpoint,read_exact_zip,write_checkpoint

def test_checkpoint_roundtrip_and_repeatability(tmp_path):
    members={"origin/adapter.bin":b"immutable","state.sqlite":b"history"}
    meta={"parent":"source","episodes":1476}
    p=tmp_path/"a.zip";q=tmp_path/"b.zip"
    sha=write_checkpoint(p,members,meta)
    assert sha==write_checkpoint(q,dict(reversed(list(members.items()))),meta)
    m,files=read_checkpoint(p,expected_sha256=sha)
    assert files==members and m["metadata"]==meta
    with pytest.raises(FileExistsError):write_checkpoint(p,members,meta)

def test_outer_digest_and_exact_set(tmp_path):
    p=tmp_path/"a.zip"
    sha=write_checkpoint(p,{"a":b"a"},{"x":1})
    with pytest.raises(ContractError):read_checkpoint(p,expected_sha256="0"*64)
    with pytest.raises(ContractError):read_exact_zip(p,expected_sha256=sha,members={"a"})
    assert read_exact_zip(p,expected_sha256=sha,members={"a","checkpoint.json"})["a"]==b"a"

def test_inner_tamper_even_with_recomputed_transport_digest(tmp_path):
    p=tmp_path/"a.zip";sha=write_checkpoint(p,{"a":b"a"},{})
    with zipfile.ZipFile(p) as z:manifest=z.read("checkpoint.json")
    q=tmp_path/"b.zip"
    with zipfile.ZipFile(q,"w") as z:
        z.writestr("a",b"changed");z.writestr("checkpoint.json",manifest)
    with pytest.raises(ContractError):read_checkpoint(q,expected_sha256=digest(q.read_bytes()))

@pytest.mark.parametrize("name",["../x","/x","x/../y","x\\y","C:/x","x//y"])
def test_unsafe_names(tmp_path,name):
    p=tmp_path/"a.zip"
    with pytest.raises(ContractError):write_checkpoint(p,{name:b"x"},{})
    assert not p.exists()
    with zipfile.ZipFile(p,"w") as z:z.writestr(name,b"x")
    with pytest.raises(ContractError):
        read_exact_zip(p,expected_sha256=digest(p.read_bytes()),members={"x"})

def test_duplicate_and_expansion_limit(tmp_path):
    p=tmp_path/"a.zip"
    with zipfile.ZipFile(p,"w") as z:
        z.writestr("a",b"x")
        with pytest.warns(UserWarning):z.writestr("a",b"y")
    with pytest.raises(ContractError):
        read_exact_zip(p,expected_sha256=digest(p.read_bytes()),members={"a"})
    q=tmp_path/"b.zip"
    with zipfile.ZipFile(q,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("a",b"x"*4096)
    with pytest.raises(ContractError):
        read_exact_zip(q,expected_sha256=digest(q.read_bytes()),members={"a"},limit=1024)
