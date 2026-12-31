"""Check the evidence set and run the six independent graders."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABS = ('hy','ij','hz','ia','ib','io')


def validate(root):
    index = json.loads((root/'index.json').read_bytes())
    expected = {key+'.json' for key in LABS}|{'clock_first.json','clock.json'}
    files = index['files']
    if (set(index)!= {'files','schema','published'} or index['schema']!='effort-1'
            or type(index['published']) is not int or index['published']!=0
            or set(files)!=expected|{'regression.txt'}
            or {p.name for p in root.glob('*.json')}!=expected|{'index.json'}):
        raise ValueError('incomplete or unexpected evidence')
    for name,row in files.items():
        raw = (root/name).read_bytes()
        if row!=dict(bytes=len(raw),sha256=sha256(raw).hexdigest()):
            raise ValueError('wrong digest or size for '+name)
    modules = (root/'regression.txt').read_text('ascii').splitlines()
    if (len(modules)!=len(set(modules)) or not modules or
            not all(m.startswith('test_') and m.isidentifier() for m in modules)):
        raise ValueError('incorrect module list')


if __name__=='__main__':
    validate(HERE)
    for name in LABS:
        subprocess.run([sys.executable,'-I','-S','-B','-W','error',
                        *(['-O'] if sys.flags.optimize else []),str(HERE/f'verify_{name}.py')],
                       timeout=1200,check=True)
