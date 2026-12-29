"""Integrity checks and independent graders for the GP–GY handoff."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABS = ('gp','gp2','stress_gp2','gq','gr','gs','gt','gu','gv','gw','gx','gy')
DATA = ('probe11gp','fusion11gp2','stress11gp2','value11gq','repeat11gq',
        'signals11gr','inquiry11gs','alignment11gt','visibility11gu','groups11gv',
        'roles11gw','ledger11gx','grants11gy')


def validate(root):
    index = json.loads((root/'index.json').read_bytes())
    files = index['files']
    if (index['schema']!='selection11gp-1' or index['published']!=0 or
            set(files)!={n+'.json' for n in DATA}|{'regression.txt'} or
            {p.name for p in root.glob('*.json')}!={n+'.json' for n in DATA}|{'index.json'}):
        raise ValueError('incomplete or unexpected archive')
    for name,row in files.items():
        raw = (root/name).read_bytes()
        if row!=dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('wrong size or digest: '+name)
    modules = (root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=289 or len(set(modules))!=289
            or any(not m.isidentifier() or not m.startswith('test_') for m in modules)):
        raise ValueError('wrong regression inventory')


def main():
    validate(HERE)
    for name in LABS:
        path = HERE/('verify_'+name+'.py')
        flags = ['-I','-S','-B','-W','error']+['-O']*sys.flags.optimize
        subprocess.run([sys.executable,*flags,str(path)],check=True,timeout=600)
    print('GP–GY: 13 reports checked, 289 regression modules listed')


if __name__=='__main__':
    main()
