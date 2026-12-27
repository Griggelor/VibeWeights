"""Reproduce the local EV–EY runs. The native weight job stays separate."""
from hashlib import sha256
import json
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
    for script, report, dest, extra in (
            ('value11ev','value11ev','value',()),
            ('restore11ev2','restore11ev2','restore',()),
            ('restore11ev2','restore11ev3','restore',('--adaptive',))):
        home = work/report
        execute(script,'train','--out',home,*extra)
        for stage in ('run','replay'):
            again = stage == 'replay'
            execute(script,stage,'--host',host,'--out',home,*extra,repeat=again)
            same((home/(dest+'.json')).read_bytes(),report)
            if script=='value11ev':
                same(execute('counter11ev','--out',home,repeat=again),'counter11ev')
    home = work/'revisit'
    args = ('--source',work/'restore11ev3'/'restore.json','--out',home)
    execute('revisit11ez','train',*args)
    for stage in ('run','replay'):
        execute('revisit11ez',stage,*args,'--host',host,repeat=stage=='replay')
        same((home/'revisit.json').read_bytes(),'revisit11ez')
    for name in ('binding11ew','contrast11ew2','registry11ex','cached11ex2'):
        for again in (False,True):
            same(execute(name, repeat=again),name)
    probe = work/'ey'
    args = ('--out',probe,'--front',work/'absent')
    execute('sparse11ey','split',*args)
    (probe/'exam.json').rename(work/'held')
    execute('ask11ek','train',*args,'--follow')
    for name in ('pool','teacher'):
        (probe/(name+'.json')).unlink()
    (work/'held').rename(probe/'exam.json')
    for stage in ('run','replay'):
        execute('ask11ek',stage,*args,'--host',host,repeat=stage=='replay')
    expected = json.loads((ARCHIVE/'sparse11ey.json').read_bytes())
    expected['donor'] = None
    for arms in expected['budgets'].values():
        for arm in ('native','shuffled','subset','permuted','uniform'):
            del arms[arm]
    if json.loads((probe/'inquiry.json').read_bytes()) != expected:
        raise ArithmeticError('local probe controls diverge from native job')
    if pins()!=before or len(before)!=15:
        raise ArithmeticError('changed recipient')
    print('15 unchanged host inputs, nine reports and 288 local EY runs match.')


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        replay(Path(work))
