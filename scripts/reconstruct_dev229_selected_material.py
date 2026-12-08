"""Reconstruct selected actual dev229 candidate without training or selection."""
import argparse,hashlib,json,zipfile
from pathlib import Path
import torch,safetensors
from safetensors.torch import load,save_file
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.serial_temporal_readout import TemporalCandidate,HEAD
from vibeweights.social_serial import require

SOURCE="81f90ce846f6bf752f6602fc6df85d3f6ba5147d6a73646bf0b7068b6854d2dc"
SELECTED="e0ad9593ed01c55caf30873b594a73b0876c99c10a9c2ba9d3d92b08a2c43470"

def reconstruct(source,recipe,out):
    require(digest(source)==SOURCE and str(torch.__version__)=="2.10.0+cpu"
            and safetensors.__version__=="0.7.0","exact reconstruction source and environment")
    raw=json.loads(recipe.read_text());m=raw["manifest"]
    require(raw["contract"]=="dev229-selected-material-reconstruction-v1"
            and m["sha256"]==SELECTED==_hash(m["manifest"])
            and set(raw["head_tensors"])==set(HEAD),"exact selected reconstruction recipe")
    with zipfile.ZipFile(source) as z:
        parent=load(z.read("serial-admission/graph/weights.safetensors"))
    head={k:torch.tensor(v,dtype=torch.float32) for k,v in raw["head_tensors"].items()}
    require(_pin(parent)==m["manifest"]["recurrence_sha256"]
            and _pin(head)==m["manifest"]["fit"]["final_sha256"]
            and all(tuple(head[k].shape)==v for k,v in HEAD.items()),"exact reconstruction tensors")
    out.mkdir(parents=True,exist_ok=False)
    save_file({**parent,**head},str(out/"weights.safetensors"))
    require(digest(out/"weights.safetensors")==m["manifest"]["weights_sha256"],
            "exact actual candidate byte digest")
    _write(out/"manifest.json",m)
    candidate=TemporalCandidate(out,expected_sha256=SELECTED);candidate.assert_live()
    return {"selected_sha256":candidate.sha,"weights_sha256":digest(out/"weights.safetensors"),
            "reconstructed_without_training":True,"admission_authorized":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("source","recipe","output"):p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args();print(json.dumps(reconstruct(a.source,a.recipe,a.output),indent=2))
