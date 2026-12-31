"""Recompute laboratory evidence. AV image checks require the pinned digits.npz."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[3]/'scripts'
IMAGES = ('jc','jd','jg','jh')
STUDIES = (*IMAGES,'je','jf_displacement','jf_reliability')
AUX = ('je_summary','je_clock','jf_sensitivity')
FILES = frozenset([name+'.json' for name in (*STUDIES,*AUX[:2],*(k+'_mnist' for k in IMAGES))]
                  + ['regression.txt'])


def validate(root):
    index = json.loads((root/'index.json').read_bytes())
    if (type(index) is not dict or set(index)!=FILES or
            {p.name for p in root.glob('*.json')}!=(FILES-{'regression.txt'})|{'index.json'}):
        raise ValueError('unexpected evidence list')
    for key in sorted(index):
        if not (root/key).is_file():
            raise ValueError('absent '+key)
        data = (root/key).read_bytes()
        if not data or index[key] != [len(data),sha256(data).hexdigest()]:
            raise ValueError('changed '+key)
    modules = (root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=87 or modules!=sorted(set(modules))
            or not all(k.isidentifier() and k.startswith('test_') for k in modules)):
        raise ValueError('test list')


def one(key,archive=None):
    before = monotonic()
    env = dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    args = [sys.executable,'-I','-B','-W','error']
    if key in IMAGES:
        file = key+('_mnist' if archive is not None else '')+'.json'
        args.extend([str(HERE/f'verify_{key}.py'),str(HERE/file)])
        if archive is not None:
            args.append(str(archive))
    else:
        script = {'je_summary':SCRIPTS/'summarize11je.py','je_clock':SCRIPTS/'check_clock11je.py'}.get(
            key,HERE/f'verify_{key}.py')
        args.extend(['-S',str(script)])
    raw = subprocess.check_output(args,timeout=1800,env=env)
    if key=='je_summary' and raw!=(HERE/'je_summary.json').read_bytes():
        raise ValueError('changed paired comparison')
    return key,round(monotonic()-before,3)


def suite(archive=None):
    tasks = IMAGES if archive is not None else ('je','jf_reliability',*IMAGES,'jf_displacement',*AUX)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for f in as_completed([pool.submit(one,name,archive) for name in tasks]):
            print('verified',*f.result(),flush=True)


if __name__=='__main__':
    if len(sys.argv)>2:
        raise SystemExit('usage: verify.py [digits.npz]')
    validate(HERE)
    suite()
    if len(sys.argv)==2:
        suite(Path(sys.argv[1]).resolve())
    else:
        print('MNIST digest only. Supply the original AV digits.npz to replay from images.')
