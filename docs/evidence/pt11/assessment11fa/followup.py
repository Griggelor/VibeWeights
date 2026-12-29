"""Reproduce the retrospective error audit and fresh FE study separately."""
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory

ARCHIVE = Path(__file__).resolve().parent
tools = run_path(str(ARCHIVE.parent/'inquiry11ek'/'reproduce.py'))
execute = tools['execute']


def replay(work):
    home = work/'fa'
    execute('assess11fa','train','--out',home)
    for again in (False,True):
        audit = subprocess.run([sys.executable,'-B','-W','error', ARCHIVE/'audit.py','--out',home],
                               cwd=tools['PROJECT'], stdout=subprocess.PIPE, check=True, timeout=180,
                               env=dict(tools['ENV'], PYTHONHASHSEED='122' if again else '10'))
        if audit.stdout != (ARCHIVE/'errors11fa.json').read_bytes():
            raise ArithmeticError('different error allocation')
        if execute('initiative11fe', repeat=again) != (ARCHIVE/'initiative11fe.json').read_bytes():
            raise ArithmeticError('different FE results')
    print('FA attribution and all FE trials match twice.')


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        replay(Path(work))
