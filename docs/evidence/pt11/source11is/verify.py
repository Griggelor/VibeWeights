"""Audit the entire round from the repository. No project imports."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import os

HERE=Path(__file__).resolve().parent
LABS=('is','iu','iu_check','iv','iw','iw_extra','ix','iz','iy','ja')
NAMES={k+'.json' for k in (*LABS,'iu_clock','ix_comparison','iy_mnist','ja_mnist')}


def validate(root):
    index=json.loads((root/'index.json').read_bytes())
    if ({p.name for p in root.glob('*.json')}!=NAMES|{'index.json'}
            or set(index)!=NAMES|{'regression.txt'}):
        raise ValueError('missing or unexpected evidence')
    for key in index:
        if not (root/key).is_file():
            raise ValueError('missing '+key)
        value=(root/key).read_bytes()
        if not value or index[key]!=[len(value),sha256(value).hexdigest()]:
            raise ValueError('changed '+key)
    modules=(root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=81 or len(set(modules))!=81 or
            not all(k.startswith('test_') and k.isidentifier() for k in modules)):
        raise ValueError('unexpected tests')


def one(key):
    name='iw' if key=='iw_extra' else key
    command=[sys.executable,'-I','-B','-W','error']
    if name not in ('iy','ja'):
        command+=['-S']
    command+=[str(HERE/f'verify_{name}.py')]
    if key=='iw_extra':
        command+=['--followup']
    subprocess.run(command,check=True,timeout=1200)
    return key


def audit_live():
    raw = subprocess.check_output(
        [sys.executable,'-I','-S','-B','-W','error',str(HERE/'audit_live.py')],
        timeout=1200)
    if raw != (HERE/'ix_comparison.json').read_bytes():
        raise ValueError('IX comparison differs')
    print('IX comparison OK',flush=True)


def suite():
    os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name in pool.map(one,LABS):
            print(name,'OK',flush=True)


if __name__=='__main__':
    validate(HERE)
    suite()
    audit_live()
    if len(sys.argv)>2:
        raise SystemExit('usage: verify.py [digits.npz]')
    if len(sys.argv)==2:
        for key in ('iy','ja'):
            subprocess.run([sys.executable,'-I','-B','-W','error',str(HERE/f'verify_{key}.py'),
                            sys.argv[1]],timeout=1200,check=True)
    else:
        print('MNIST digest only. Pass the original AV digits.npz for image replay.')
