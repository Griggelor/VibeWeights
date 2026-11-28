"""Shared label-free compressed perception of native instruction activations."""
import json
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .factory import digest
from .fragment_adapters import FrozenPrefix
from .qwen3_fragments import _hash,_write

CONTRACT='latent-impulse-pca-v1'


def fit_impulse(source,instructions,*,output,rank=16):
    if (not isinstance(source,FrozenPrefix) or source.mode!='pretrained'
        or type(instructions) not in (tuple,list) or not 4<=len(instructions)<=64
        or type(rank) is not int or not 1<=rank<=63):
        raise ContractError('latent impulse fit contract')
    cases=[source.tokens(x) for x in instructions]
    if len(set(cases))!=len(cases) or sum(map(len,cases))>1024:
        raise ContractError('latent impulse distinct token budget')
    output=Path(output).resolve()
    if output.exists():raise ContractError('latent impulse output exists')
    x=torch.stack([source.features(v) for v in cases]).double()
    center=x.mean(0);_,s,vh=torch.linalg.svd(x-center,full_matrices=False)
    r=min(rank,len(x)-1,x.shape[1])
    if not torch.isfinite(s).all() or float(s[r-1])<=1e-8:
        raise ContractError('latent impulse insufficient variance')
    t={'center':center.float(),'basis':vh[:r].T.contiguous().float()}
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.latent-impulse-',dir=output.parent))
    try:
        path=stage/'impulse.safetensors';save_file(t,str(path),metadata={'contract':CONTRACT})
        m={'contract':CONTRACT,'source':source.ref,'rank':r,'width':r+1,
            'training_sha256':_hash(cases),'training_cases':len(cases),'training_tokens':sum(map(len,cases)),
            'training_latent_sha256':_hash(x.tolist()),'artifact_sha256':digest(path),
            'artifact_bytes':path.stat().st_size,'singular_values':s.tolist(),
            'retained_variance':float(s[:r].square().sum()/s.square().sum()),
            'constant_component':.5,'torch':str(torch.__version__)}
        _write(stage/'manifest.json',{'manifest':m,'sha256':_hash(m)});stage.rename(output);return m
    finally:
        if stage.exists():shutil.rmtree(stage)


class LatentImpulse:
    """A shared perception representation, not a trained task router."""
    def __init__(self,source,root):
        if not isinstance(source,FrozenPrefix):raise ContractError('latent impulse source')
        root=Path(root);env=json.loads((root/'manifest.json').read_text(encoding='utf-8'));m=env['manifest']
        if (_hash(m)!=env['sha256'] or m['contract']!=CONTRACT or m['source']!=source.ref
            or source.mode!='pretrained' or m['constant_component']!=.5):
            raise ContractError('latent impulse manifest/source')
        rank=m['rank'];h=source.store.config.hidden_size
        if type(rank) is not int or not 1<=rank<=min(63,h) or m['width']!=rank+1:
            raise ContractError('latent impulse dimension')
        path=root/'impulse.safetensors'
        if path.stat().st_size!=m['artifact_bytes'] or path.stat().st_size>4*4096*64+65536 or digest(path)!=m['artifact_sha256']:
            raise ContractError('latent impulse artifact integrity')
        t=load_file(str(path));shapes={'center':(h,),'basis':(h,rank)}
        if set(t)!=set(shapes) or any(t[k].shape!=shape or t[k].dtype!=torch.float32 or not torch.isfinite(t[k]).all() for k,shape in shapes.items()):
            raise ContractError('latent impulse tensor contract')
        self.source=source;self.m=m;self.t=t;self.width=m['width'];self.sha256=env['sha256']
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})

    @torch.inference_mode()
    def encode(self,tokens):
        if (_hash(self.m)!=self.sha256 or self.source.ref!=self.m['source']
            or _hash(self.source.store.manifest)!=self.source.ref['store_sha256']
            or _hash({k:v.tolist() for k,v in sorted(self.t.items())})!=self._tensor_sha):
            raise ContractError('latent impulse changed')
        x=self.source.features(tokens)
        z=(x-self.t['center'])@self.t['basis']
        norm=float(z.norm())
        if not torch.isfinite(z).all() or norm<=1e-8:raise ContractError('latent impulse degenerate')
        # Shared nonsemantic constant component; remaining unit-budget
        # direction comes entirely from unsupervised native activations.
        return tuple(torch.cat((torch.tensor([.5]),z*(.75**.5/norm))).tolist())
