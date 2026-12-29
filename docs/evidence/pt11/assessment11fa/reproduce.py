"""Reproduce the local experiments. The native FD job is separate."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ARCHIVE = Path(__file__).resolve().parent
execute = run_path(str(ARCHIVE.parent/'inquiry11ek'/'reproduce.py'))['execute']


def same(raw, name):
    if raw != (ARCHIVE/(name+'.json')).read_bytes():
        raise ArithmeticError('mismatch in '+name)


def replay(work):
    host = work/'host'
    host.mkdir()
    for step in ('curriculum11dg','context11dk','compare11dr','remedy11dt',
                 'study11du','refer11dz','route11eb','contexts11eh'):
        execute(step, 'fit', '--out', host)
    def pins():
        return {p.name: sha256(p.read_bytes()).hexdigest() for p in host.iterdir() if p.is_file()}
    before = pins()
    args = ('--out', work/'fa', '--host', host)
    execute('assess11fa', 'train', *args)
    head = work/'fa'/'head.json'
    same(head.read_bytes(), 'head11fa')
    check = ('--head', head, '--expected', sha256(head.read_bytes()).hexdigest())
    for again in (False, True):
        execute('assess11fa', 'replay' if again else 'run', *args, repeat=again)
        same((work/'fa'/'assess.json').read_bytes(), 'assess11fa')
        same(execute('confidence11fa2', '--host', host, repeat=again), 'confidence11fa2')
        for script in ('inquiry11fb','resume11fc'):
            same(execute(script, repeat=again), script)
        same(execute('review11fc', *check, repeat=again), 'review11fc')
        for mode in ('local', 'ceiling'):
            same(execute('ceiling11fd', mode, repeat=again), mode+'11fd')
    if pins()!=before or len(before)!=15:
        raise ArithmeticError('changed recipient')
    print('15 unchanged host inputs. Local reports match.')


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        replay(Path(work))
