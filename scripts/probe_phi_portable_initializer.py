"""dev380 exact common initializer material export and platform-independent load."""
import argparse
import platform
from pathlib import Path
import probe_theta3b_phi_learned_delta as old
from probe_native_bootstrap_comparison import model_hash,sha_file,dump,read,require
CONTRACT='dev380-portable-phi-initializer-v1'

def export(out):
    import torch
    from safetensors.torch import save_file
    torch.set_num_threads(2)
    m=old.abi.adapter()
    require(model_hash(m)==old.INIT_HASH,'historical exact initializer only')
    out.mkdir(parents=True,exist_ok=False)
    state=old.abi.canonical(m.state_dict())
    save_file({k:v.contiguous().clone() for k,v in state.items()},str(out/'initializer.safetensors'))
    dump(out/'manifest.json',dict(contract=CONTRACT,model_sha256=old.INIT_HASH,
        state_sha256=old.ref.state_digest(state),file_sha256=sha_file(out/'initializer.safetensors'),
        native_order=list(old.abi.ORDER),seed=343,torch=torch.__version__,platform=platform.system(),
        trained_weights_present=False,training_steps=0,admission=False))

def verify(folder,out):
    import torch
    from safetensors.torch import load_file
    torch.set_num_threads(2)
    require(set(p.name for p in folder.iterdir())=={'initializer.safetensors','manifest.json'},'exact package')
    r=read(folder/'manifest.json')
    require(r['contract']==CONTRACT and r['model_sha256']==old.INIT_HASH and r['native_order']==list(old.abi.ORDER)
        and r['file_sha256']==sha_file(folder/'initializer.safetensors') and not r['trained_weights_present']
        and r['training_steps']==0 and not r['admission'],'exact initializer receipt')
    s=old.abi.canonical(load_file(str(folder/'initializer.safetensors')))
    require(old.ref.state_digest(s)==r['state_sha256'],'exact tensor hash')
    m=old.abi.adapter();fresh=model_hash(m)
    m.load_state_dict(s,strict=True)
    require(model_hash(m)==old.INIT_HASH,'exact historical loaded material, not fresh RNG')
    require(not bool(m.output.weight.any()),'zero output')
    with torch.inference_mode():
        x=torch.ones(1,2,3072);v=m(x,x)
    require(not bool(v.any()) and model_hash(m)==old.INIT_HASH,'zero residual and frozen material')
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',platform=platform.system(),
        torch=torch.__version__,fresh_seed_hash=fresh,fresh_seed_matches=fresh==old.INIT_HASH,
        loaded_model_sha256=model_hash(m),loaded_state_sha256=old.ref.state_digest(m.state_dict()),
        initializer_file_sha256=r['file_sha256'],zero_residual=True,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('export','verify'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--bundle',type=Path)
    a=p.parse_args()
    if a.phase=='export':export(a.output)
    else:
        require(a.bundle is not None,'bundle required');verify(a.bundle,a.output)
if __name__=='__main__':main()
