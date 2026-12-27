"""Rebuild all local evidence with a fresh reader, no weights or network."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

ARCHIVE = Path(__file__).resolve().parent
execute = run_path(str(ARCHIVE.parent/'inquiry11ek'/'reproduce.py'))['execute']


def same(raw, filename):
    if (ARCHIVE/filename).read_bytes() != raw:
        raise ArithmeticError('mismatch in '+filename)


def replay(work):
    host = work/'host'
    host.mkdir()
    for step in ('curriculum11dg','context11dk','compare11dr','remedy11dt',
                 'study11du','refer11dz','route11eb','contexts11eh'):
        execute(step, 'fit', '--out', host)
    def pins():
        return {p.name: sha256(p.read_bytes()).hexdigest() for p in host.iterdir() if p.is_file()}
    before = pins()
    for stage in ('run','replay'):
        again = stage == 'replay'
        for name in ('discover11eq','retain11eq3','durable11er'):
            args = ('--host', host) if name == 'discover11eq' else ()
            same(execute(name, *args, repeat=again), name+'.json')
        execute('origins11es', stage, '--host', host, '--out', work, repeat=again)
        same((work/'origins11es.json').read_bytes(), 'origins11es.json')

    probe = work/'probe'
    execute('lesson11ek', '--panel','probe','--out',probe)
    (probe/'exam.json').rename(work/'held')
    args = ('--out', probe, '--front', work/'absent')
    execute('ask11ek','train',*args,'--follow')
    for name in ('pool','teacher'):
        (probe/(name+'.json')).unlink()
    (work/'held').rename(probe/'exam.json')
    for stage in ('run','replay'):
        execute('ask11ek',stage,*args,'--host',host,repeat=stage=='replay')
    expected = json.loads((ARCHIVE/'probe.json').read_bytes())
    expected['donor'] = None
    for arms in expected['budgets'].values():
        del arms['native'], arms['shuffled']
    if json.loads((probe/'inquiry.json').read_bytes()) != expected:
        raise ArithmeticError('local probe controls diverge from native job')

    for name in ('ep','ep2','et'):
        home = work/name
        script = 'traffic11et' if name == 'et' else 'utility11ep'
        extra = ('--adaptive',) if name == 'ep2' else ()
        execute(script,'train','--out',home,*extra)
        for stage in ('run','replay'):
            execute(script,stage,'--out',home,'--host',host,*extra,repeat=stage=='replay')
        path = home/('traffic.json' if name == 'et' else 'utility.json')
        same(path.read_bytes(), name+'.json')
    home = work/'eu'
    execute('portfolio11eu','train','--out',home)
    for stage in ('run','replay'):
        execute('portfolio11eu',stage,'--out',home,'--host',host,repeat=stage=='replay')
    same((home/'portfolio.json').read_bytes(), 'portfolio.json')
    if pins() != before:
        raise ArithmeticError('changed recipient')
    print(len(before), 'unchanged host inputs, eight reports and 288 local probe runs match.')


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        replay(Path(work))
