"""Integrity checks and independent graders for the GF–GO handoff."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABS = ('gf','gg','gg2','gh','gi','gj','gk','gl','gm','gn','go','repeat_gm')
DATA = ('advice11gf','horizon11gg','repeat11gg','partial11gg2','specialists11gh',
        'journal11gi','branches11gj','syllabus11gk','adapt11gl','fused11gm',
        'repeat11gm','adapt11gn','cross11go','repeat11go')


def validate(root):
    index = json.loads((root/'index.json').read_bytes())
    files = index['files']
    if (index['schema']!='social11gf-1' or index['published']!=0 or
            set(files)!={n+'.json' for n in DATA}|{'regression.txt'} or
            {p.name for p in root.glob('*.json')}!={n+'.json' for n in DATA}|{'index.json'}):
        raise ValueError('incomplete or unexpected archive')
    for name,row in files.items():
        raw = (root/name).read_bytes()
        if row!=dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('wrong size or digest: '+name)
    modules = (root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=274 or len(set(modules))!=274
            or any(not m.isidentifier() or not m.startswith('test_') for m in modules)):
        raise ValueError('wrong regression inventory')


def main():
    validate(HERE)
    for name in LABS:
        path = HERE/('verify_'+name+'.py')
        flags = ['-I','-S','-B','-W','error']+['-O']*sys.flags.optimize
        subprocess.run([sys.executable,*flags,str(path)],check=True,timeout=240)
    print('GF–GO: 14 reports checked, 274 regression modules listed')


if __name__=='__main__':
    main()
