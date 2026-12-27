"""Inject errors into disposable copies, including freshly recomputed hashes."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
verify = run_path(str(ROOT/'verify.py'))['main']
CASES = (
    ('value11ev','groups stable joint runs 0 spent',61),
    ('counter11ev','fixed_history ratio changed',52),
    ('restore11ev2','groups swap ratio runs 0 wait',0),
    ('restore11ev3','passed',False),
    ('binding11ew','arms binding scores separate correct',0),
    ('contrast11ew2','scores reviewed novel wrong',0),
    ('registry11ex','runs 1 after_origin new',12),
    ('cached11ex2','withdrawal path','hit'),
    ('sparse11ey','donor part bytes_read',-1),
    ('revisit11ez','groups stable regular target 0 spent',8),
)


def main():
    with TemporaryDirectory() as work:
        root = Path(work)
        for p in ROOT.glob('*.json'):
            (root/p.name).write_bytes(p.read_bytes())
        with redirect_stdout(StringIO()):
            verify(root)
        for name, path, bad in CASES:
            p = root/(name+'.json')
            raw = p.read_bytes()
            data = json.loads(raw)
            fields = [int(x) if x.isdecimal() else x for x in path.split()]
            node = data
            for k in fields[:-1]:
                node = node[k]
            if node[fields[-1]] == bad:
                raise ArithmeticError('no change in '+name)
            node[fields[-1]] = bad
            damaged = json.dumps(data,sort_keys=True,separators=(',',':')).encode()+b'\n'
            p.write_bytes(damaged)
            index = json.loads((ROOT/'index.json').read_bytes())
            index['reports'][name] = dict(bytes=len(damaged),sha256=sha256(damaged).hexdigest())
            if name=='sparse11ey':
                for run in index['native']:
                    run['expected'] = sha256(damaged).hexdigest()
            (root/'index.json').write_text(json.dumps(index),encoding='utf-8')
            try:
                verify(root)
            except ValueError as exc:
                print(name, str(exc))
            else:
                raise ArithmeticError('undetected change in '+name)
            p.write_bytes(raw)
            (root/'index.json').write_bytes((ROOT/'index.json').read_bytes())
        verify(root)


if __name__=='__main__':
    main()
