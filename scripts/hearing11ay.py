"""Convert pinned English Free Spoken Digit Dataset waveforms to train/test features."""
from pathlib import Path
import json
from hashlib import sha256
import argparse
import numpy as np
from vibeweights.ear11ay import features,waveform

HELD='yweweler'


def extract(root,out):
    expected={s:k for k,s in (row.split() for row in (root/'checksums.txt').read_text().splitlines())}
    rows=[]
    for path in sorted((root/'recordings').glob('*.wav')):
        if sha256(path.read_bytes()).hexdigest()!=expected['recordings/'+path.name]:
            raise ValueError('unexpected recording')
        d,voice,take=path.stem.split('_')
        split=2 if voice==HELD else int(int(take)<5)
        rows.append((features(waveform(str(path))),int(d),split,path.stem))
    x,y,s,keys=map(np.asarray,zip(*rows))
    if np.bincount(s).tolist()!=[2250,250,500]:
        raise ValueError('unexpected split')
    for mask in range(3):
        print(mask,np.bincount(y[s==mask]),flush=True)
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'speech.npz',x=x,y=y,s=s,keys=keys)
    print(sha256((out/'speech.npz').read_bytes()).hexdigest())


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path)
    a.add_argument('out',type=Path)
    p=a.parse_args()
    extract(p.source,p.out)
