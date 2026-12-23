"""Verify all PT11AX snapshots against the published fingerprints and next 32 decisions."""
import argparse
from hashlib import sha256
from study11ax import Student,HERE,SEEDS,Path,json,read,seal,require,exam,np
from vibeweights.workshop11ax import Workshop
from board11ax import measure


def verify(root):
    for name,digest in json.loads((root/'manifest.json').read_text()).items():
        file=root/name
        require(file.resolve().is_relative_to(root.resolve()) and sha256(file.read_bytes()).hexdigest()==digest,'file '+name)
    with np.load(root/'features.npz',allow_pickle=False) as data:
        require(json.loads(json.dumps(measure(data)))==json.loads((HERE/'board.json').read_text()),'lecture')
    for i,seed in enumerate(SEEDS):
        def load(name):
            r=json.loads((HERE/name).read_text())
            require(json.loads((root/'ax'/name).read_text())==r,'metadata')
            return r
        for mode in ('free','cycle'):
            r=load(f'{seed}-{mode}-16384.json')
            s=Student.load(root,i,root/'ax'/r['file'],r['token'])
            require(exam(s)==r['exam'],'exam result')
            for _ in range(32):
                s.step()
            require(seal(*s.export())==r['next'],'continuation')
            w=load(f'work/{seed}-{mode}-work-4096.json')
            base=load(f'{seed}-free-16384.json')
            z=Workshop(Student.load(root,i,root/'ax'/base['file'],base['token']),mode)
            require(w['parent']==base['token'],'workshop parent')
            z.load(*read(root/'ax'/'work'/w['file'],w['token']))
            require(seal(*z.export())==w['token'],'workshop')
            for _ in range(32):
                z.practice()
            require(seal(*z.export())==w['next'],'further practice')
            print(seed,mode,'verified',flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    verify(a.parse_args().root)
