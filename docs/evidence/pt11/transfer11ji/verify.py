"""Audit the immutable experiment inventory and optionally reconstruct selected studies."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
IMAGES = ('ji','jj','jm','jn','jr')
TEXT = ('jo','jp','jq','js','jt','ju','jw','jx')
SYNTHETIC = ('jk','jk_clock','jl_ask','jl_reserve','jl_sensitivity')
DATASETS = ('fashion','kmnist')
FILES = frozenset([f'{k}.json' for k in (*IMAGES,*TEXT,'jk','jk_summary','jk_clock',
                                          'jl_ask','jl_reserve','jn_clock')]
                  + [f'{k}_{name}.json' for k in (*IMAGES,'inputs') for name in DATASETS]
                  + ['regression.txt'])


def audit(folder=HERE):
    actual = {p.name for p in folder.glob('*.json')}
    raw = (folder/'index.json').read_bytes()
    records = json.loads(raw)
    if (actual != FILES-{'regression.txt'}|{'index.json'} or set(records)!=FILES
            or raw!=json.dumps(records,indent=2,sort_keys=True).encode()+b'\n'):
        raise ValueError('different record inventory')
    for name in sorted(FILES):
        data = (folder/name).read_bytes()
        if not data or records[name] != [len(data),sha256(data).hexdigest()]:
            raise ValueError('changed record '+name)
    modules = (folder/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=105 or sorted(set(modules))!=modules
            or not all(k.startswith('test_') and k.isidentifier() for k in modules)):
        raise ValueError('bad regression list')
    print('Inventory OK',len(records),'entries,',len(modules),'test modules',flush=True)


def check(name,*args,expected=None):
    before = time.monotonic()
    env = dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    result = subprocess.run([sys.executable,'-I','-B','-W','error',str(HERE/(name+'.py')),*args],
                            check=True,env=env,stdout=subprocess.PIPE)
    if expected is not None and result.stdout!=(HERE/expected).read_bytes():
        raise ValueError('summary mismatch')
    print(name,'OK',round(time.monotonic()-before,3),'s',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local',action='store_true',help='UCI and simulated streams')
    parser.add_argument('--text',type=Path,help='directory containing the five pinned files')
    for name in DATASETS:
        parser.add_argument('--'+name,type=Path,help='directory containing four original IDX archives')
    args = parser.parse_args()
    audit()
    if args.local:
        for study in (*IMAGES,*SYNTHETIC):
            check('verify_'+study)
        check('report_jk',expected='jk_summary.json')
        check('report_jn',HERE/'jn.json')
    for source in DATASETS:
        root = getattr(args,source)
        if root:
            check('verify_inputs',root,HERE/f'inputs_{source}.json')
            for study in IMAGES:
                check('verify_'+study,HERE/f'{study}_{source}.json',root)
    if args.text:
        for study in TEXT:
            check('verify_'+study,HERE/f'{study}.json',args.text)
    if not any(vars(args).values()):
        print('Digest audit only. Supply --local or the original data directories for reconstruction.')


if __name__=='__main__':
    main()
