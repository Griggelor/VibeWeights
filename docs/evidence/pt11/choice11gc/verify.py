"""One standard-library check for the GC–GE archive. No learner or network."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DATA = ('choice11gc','pool11gc','training11gc','model11gc','trace11gc',
        'local11gd','model11gd','transfer11ge','bridge11ge')


def validate(root):
    files = json.loads((root/'index.json').read_bytes())['files']
    if (set(files)!={n+'.json' for n in DATA}|{'regression.txt'}
            or {p.name for p in root.glob('*.json')}!={n+'.json' for n in DATA}|{'index.json'}):
        raise ValueError('incomplete or unexpected archive')
    for name,row in files.items():
        raw = (root/name).read_bytes()
        if row!=dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('wrong size or digest: '+name)
    modules = (root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=257 or len(set(modules))!=257
            or any(not m.isidentifier() or not m.startswith('test_') for m in modules)):
        raise ValueError('wrong module list')


if __name__=='__main__':
    validate(HERE)
    for script in ('verify_gc','verify_gd','verify_ge','verify_bridge11ge'):
        cmd = [sys.executable,'-I','-B','-W','error']
        if sys.flags.optimize:
            cmd.append('-O')
        subprocess.run(cmd+[str(HERE/(script+'.py'))],check=True,timeout=240)
    print('9 JSON artifacts, 257 test modules, GC through GE OK')
