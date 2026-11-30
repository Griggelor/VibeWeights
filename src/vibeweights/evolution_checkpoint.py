"""Portable integrity-bound experimental population checkpoints."""
import hashlib
import io
import json
import zipfile
from pathlib import Path
from .abi import ContractError

MAX_BYTES=128*1024**2
MANIFEST="checkpoint.json"
CONTRACT="evolution-checkpoint-v1"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def _name(name):
    if (type(name) is not str or not name or "\\" in name or ":" in name
        or any(p in ("",".","..") for p in name.split("/"))):
        raise ContractError("checkpoint member name")
    return name

def _read(path, expected_sha256, limit):
    if type(limit) is not int or not 1<=limit<=MAX_BYTES:
        raise ContractError("checkpoint byte limit")
    if type(expected_sha256) is not str or len(expected_sha256)!=64:
        raise ContractError("checkpoint digest required")
    with Path(path).open("rb") as f:
        data=f.read(limit+1)
    if len(data)>limit or digest(data)!=expected_sha256:
        raise ContractError("checkpoint archive digest or size")
    return data

def _unpack(data, limit):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos=z.infolist()
            names=[_name(i.filename) for i in infos]
            if (not names or len(names)>256 or len(names)!=len(set(names))
                or any(i.is_dir() for i in infos) or sum(i.file_size for i in infos)>limit):
                raise ContractError("checkpoint archive members or size")
            return {i.filename:z.read(i) for i in infos}
    except ContractError:
        raise
    except (zipfile.BadZipFile,RuntimeError,NotImplementedError,ValueError) as e:
        raise ContractError("checkpoint archive invalid") from e

def read_exact_zip(path, *, expected_sha256, members, limit=MAX_BYTES):
    """Authenticate transport before decompression; never extract to filesystem."""
    expected=set(_name(n) for n in members)
    files=_unpack(_read(path,expected_sha256,limit),limit)
    if set(files)!=expected:
        raise ContractError("checkpoint exact member set")
    return files

def write_checkpoint(path, members, metadata):
    """Create a deterministic archive containing immutable member digests."""
    if type(members) is not dict or type(metadata) is not dict or MANIFEST in members:
        raise ContractError("checkpoint contents")
    files={_name(n):v for n,v in members.items()}
    if not files or len(files)>255 or any(type(v) is not bytes for v in files.values()):
        raise ContractError("checkpoint contents")
    manifest={"contract":CONTRACT,"metadata":metadata,
              "members":{n:digest(v) for n,v in sorted(files.items())}}
    try:
        files[MANIFEST]=(json.dumps(manifest,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
    except (ValueError,TypeError) as e:
        raise ContractError("checkpoint metadata") from e
    if sum(map(len,files.values()))>MAX_BYTES:
        raise ContractError("checkpoint byte limit")
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            z.writestr(info,data,compresslevel=6)
    raw=buf.getvalue()
    if len(raw)>MAX_BYTES:
        raise ContractError("checkpoint byte limit")
    with Path(path).open("xb") as f:
        f.write(raw)
    return digest(raw)

def read_checkpoint(path, *, expected_sha256, limit=MAX_BYTES):
    """External digest is required; self-reported member hashes are not trust."""
    files=_unpack(_read(path,expected_sha256,limit),limit)
    try:
        manifest=json.loads(files.pop(MANIFEST))
        if (type(manifest) is not dict or set(manifest)!={"contract","metadata","members"}
            or manifest["contract"]!=CONTRACT or type(manifest["metadata"]) is not dict
            or type(manifest["members"]) is not dict
            or set(manifest["members"])!=set(files)
            or any(digest(v)!=manifest["members"][n] for n,v in files.items())):
            raise ContractError("checkpoint member integrity")
    except ContractError:
        raise
    except (KeyError,ValueError,TypeError) as e:
        raise ContractError("checkpoint manifest") from e
    return manifest,files
