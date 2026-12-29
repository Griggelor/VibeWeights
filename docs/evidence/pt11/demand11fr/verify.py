"""Validate the full FR–GB archive with the standard library, also under -O."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABS = ('fr','fs','ft','fu','fv','fw','fx','fy','fz','ga','gb')
DATA = ('models','forecast','weights','demand11fr','sources11fs','meaning11ft','transfer11fu',
        'transfer11fv','caution11fw','reserve11fx','reallocate11fy','partial11fz',
        'filter11ga','retarget11gb')


def main():
    index = json.loads((HERE/'index.json').read_bytes())
    raw = (HERE/'regression.txt').read_bytes()
    modules = raw.decode('ascii').splitlines()
    if (index['regression'] != dict(sha256=sha256(raw).hexdigest(),modules=len(modules))
            or len(modules)!=len(set(modules)) or len(modules)!=250
            or not all(n.isidentifier() and n.startswith('test_') for n in modules)):
        raise ValueError('unexpected regression selection')
    files = index['files']
    if (set(files)!={name+'.json' for name in DATA}
            or set(p.name for p in HERE.glob('*.json'))!=set(files)|{'index.json'}):
        raise ValueError('incomplete or unexpected archive')
    for name,expected in files.items():
        raw = (HERE/name).read_bytes()
        if expected != dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('size or digest mismatch: '+name)
    for lab in LABS:
        command = [sys.executable,'-B','-W','error']
        if sys.flags.optimize:
            command.append('-O')
        job = subprocess.run(command+[str(HERE/('verify_'+lab+'.py'))],
                             timeout=180,check=True,stdout=subprocess.PIPE)
        print(lab,'OK',sha256(job.stdout).hexdigest(),flush=True)
    print(len(files),'artifacts,',len(LABS),'studies OK')


if __name__=='__main__':
    main()
