"""Revisit the original worksheets. Requires the full predecessor and its regenerable cache."""
import argparse
from material11ax import AW,HERE,SEEDS,json,Path,require
from study11ax import Student,seal
from worksheet11aw import Pupil,Leaves,exam


def replay(root,leaves,states):
    bank=Leaves(root,leaves,json.loads((AW/'leaves.json').read_text()))
    out={}
    for i,seed in enumerate(SEEDS):
        r=json.loads((HERE/f'{seed}-free-16384.json').read_text())
        s=Student.load(root,i,states/r['file'],r['token'])
        old=Pupil.restore(root,i,bank,root/'state'/f'{seed}-dialog.npz',s.parent)
        before=exam(old)['all']
        old.hand=s.hand
        hand=exam(old)['all']
        old.book=s.book
        both=exam(old)['all']
        require(seal(*s.export())==r['token'],'retention mutation')
        out[seed]=dict(before=before,hand=hand,both=both)
        print(seed,before['first'],hand['first'],both['first'],flush=True)
    return out


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('root','leaves','states','out'):
        a.add_argument(arg,type=Path)
    p=a.parse_args()
    (p.out/'retention.json').write_text(json.dumps(replay(p.root,p.leaves,p.states),indent=1)+'\n')
