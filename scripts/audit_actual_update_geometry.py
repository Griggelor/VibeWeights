"""Audit actual rounded dev525 updates without reconstructing the parent.

The original parent tensor is NOT in these artifacts. Given exact reported
relative update norms and same-parent candidate tensors, triangle bounds
and pair distances constrain update cosines. Never estimate an exact parent
or claim causal identification of the observed interference.
"""
import argparse,hashlib,itertools,json,math,zipfile
from pathlib import Path
import torch
from safetensors.torch import load
from vibeweights.dialogue_learning import require
from vibeweights.native_full_material import tensor_sha
from probe_conversational_fact_offspring import dump

PINS={
 'a':('8232a9303b52de09245e37fe92acc670e0802e84a337407814b589db22180abd',
      '655d75fa1aecf88a7e3a32022934812108a73e8027fabdeee436f24a5cdada07'),
 'b':('e723d40a47ce6e9fa524c6bc1ad865434ffc3876a20ff6288ce69f6192a3cc45',
      '02469497a72233ca5946cc90933f4a3dd5030a689dda5e0dc7ae4b2a6bbf3aea')}
PARENT='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
ARMS=('aligned','random','blind')
BLOCK=1000000

def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def norm(t):
    x=t.flatten()
    return math.sqrt(math.fsum(float(x[i:i+BLOCK].double().square().sum()) for i in range(0,len(x),BLOCK)))
def distance(a,b):
    require(a.shape==b.shape and a.dtype==b.dtype,'matched rounded tensor ABI')
    a=a.flatten();b=b.flatten()
    return math.sqrt(math.fsum(float((a[i:i+BLOCK].double()-b[i:i+BLOCK].double()).square().sum()) for i in range(0,len(a),BLOCK)))

def infer(weights,relative):
    require(set(weights)==set(relative) and len(weights)>=2 and all(0<r<1 for r in relative.values()),
            'same-parent candidate relative norms required')
    norms={k:norm(t) for k,t in weights.items()}
    require(all(math.isfinite(v) and v>0 for v in norms.values()),'finite nonzero candidate norms')
    # ||W_i||/(1+r_i) <= ||W_parent|| <= ||W_i||/(1-r_i).
    # Margin protects against ordinary float reductions, not false reports.
    lo=max(norms[k]/(1+relative[k]) for k in weights)*(1-1e-10)
    hi=min(norms[k]/(1-relative[k]) for k in weights)*(1+1e-10)
    require(lo<=hi,'consistent same-parent norm bounds')
    pairs=[]
    for a,b in itertools.combinations(sorted(weights),2):
        d=distance(weights[a],weights[b]);ra,rb=relative[a],relative[b]
        def cosine(n):return (ra*ra+rb*rb-(d/n)**2)/(2*ra*rb)
        lower=max(-1.,cosine(lo)-1e-10);upper=min(1.,cosine(hi)+1e-10)
        require(lower<=upper,'consistent candidate pair geometry')
        # Fraction of mean squared update norm in the shared mean vector.
        def shared(c):return (ra*ra+rb*rb+2*ra*rb*c)/(2*(ra*ra+rb*rb))
        pairs.append(dict(a=a,b=b,absolute_frobenius_distance=d,
            relative_parent_distance_bounds=[d/hi,d/lo],
            update_cosine_bounds=[lower,upper],
            shared_mean_energy_fraction_bounds=[shared(lower),shared(upper)]))
    return dict(candidate_norms=norms,parent_norm_bounds=[lo,hi],pairs=pairs,
                exact_parent_tensor_available=False)

def inspect(path,world):
    expected,report_sha=PINS[world]
    require(path.stat().st_size<=256*1024**2 and sha(path)==expected,'exact original dev525 archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)=={'report.json','source.sqlite','bundle.json','compiled.json',*(k+'.safetensors' for k in ARMS)}
                and sum(i.file_size for i in z.infolist())<=512*1024**2 and z.testzip() is None,'exact bounded original members')
        raw=z.read('report.json');r=json.loads(raw)
        require(digest(raw)==report_sha and r['contract']=='dev525-native-answer-learning-competition-v1'
                and r['status']=='COMPLETED' and r['world']==world and r['source']['state_sha256']==PARENT
                and r['source_unchanged'] is True and r['all_candidates_frozen_before_held'] is True
                and r['admission'] is False,'exact completed original source and disposition')
        weights={};relative={}
        for arm in ARMS:
            c=r['construction'][arm];data=z.read(arm+'.safetensors')
            require(c['status']=='CONSTRUCTED' and c['projection']=='model.layers.31.mlp.down_proj.weight'
                    and digest(data)==c['weight_file_sha256'],'exact original rounded weight file')
            t=load(data);require(set(t)=={'weight'},'exact tensor member')
            w=t['weight']
            require(w.shape==(3072,8192) and w.dtype==torch.bfloat16 and tensor_sha(w)==c['weight_tensor_sha256'],
                    'exact native tensor identity')
            k=world+'-'+arm;weights[k]=w;relative[k]=c['realized_relative_change']
        return weights,relative,r['source']
def main():
    p=argparse.ArgumentParser();p.add_argument('--a',type=Path,required=True);p.add_argument('--b',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);x=p.parse_args()
    require(not x.output.exists(),'new audit output')
    a,ra,sa=inspect(x.a,'a');b,rb,sb=inspect(x.b,'b');require(sa==sb,'identical pinned native source')
    result=infer({**a,**b},{**ra,**rb})
    result.update(contract='dev532-actual-update-geometry-v1',archive_pins=PINS,
        parent_state_sha256=PARENT,training_steps=0,admission=False,
        reported_relative_norms_trusted=True,causal_interference_identified=False)
    dump(x.output,result)
if __name__=='__main__':main()
