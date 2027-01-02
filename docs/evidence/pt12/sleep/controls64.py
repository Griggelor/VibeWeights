"""N64 evidence controls. Only learned predictions cross the restart boundary."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

from vibeweights import growth12, sprout12


_ROOT = Path(__file__).resolve().parents[1]
_N62 = _ROOT / 'validation'
# Exactly study63.PARAMS, without importing the studies that mutate sys.path.
_PARAMS = json.loads((_ROOT / 'paths' / 'selector.json').read_bytes())['new']['long']


def _train(pool, truth):
    if len(pool) != 32:
        raise ValueError('expected 32 available questions')
    model = sprout12.Growth(pool[:24], pool[24:], [], _PARAMS)
    asked = []
    for _ in range(24):
        ticket, x = model.issue()
        if x not in pool or x in asked:
            raise ValueError('out-of-pool or duplicate question')
        asked.append(x)
        model.reply(ticket, truth(x))
    result = model.contest()
    if result.count != 24:
        raise ValueError('incomplete local training')
    return asked, result.head


def _mask(head):
    return sum(growth12.infer(head, f'{i:06b}') << i for i in range(64))


def baseline(pool, truth):
    """Source-free Growth chooses all 24 of its own questions."""
    asked, head = _train(pool, truth)
    return asked, _mask(head)


def memories() -> dict[str, int]:
    """Recover local fruit heads using only the 24 billed replies per task."""
    teach, extra, _ = runpy.run_path(str(_N62 / 'blind.py'))['split']()
    judge = runpy.run_path(str(_N62 / 'blind_judge.py'))['truth']
    rows = json.loads((_N62 / 'result.json').read_bytes())['result']['local']['rows']
    bank = {}
    for i, row in zip(range(8), rows, strict=True):
        def answer(x):
            if x not in row['queries']:
                raise ValueError('unrecorded fruit question')
            return judge(i, x)

        asked, head = _train(teach + extra, answer)
        tag = growth12.digest(head)
        if asked != row['queries'] or tag != row['id'] or tag in bank:
            raise ValueError('N62 local history mismatch')
        bank[tag] = _mask(head)
    return bank


_READER = """\
with open('dream_read.py', 'rb') as source:
    exec(source.read())
with open(0) as lines:
    for line in lines:
        mask = int(line)
        print(''.join(str(predict(mask, f'{i:06b}')) for i in range(64)))
"""


def cold(masks):
    """Read each mask in an isolated interpreter with a copy of the serving code."""
    from vibeweights import dream_read

    if any(type(m) is not int or not 0 <= m < 1 << 64 for m in masks):
        raise ValueError('invalid prediction mask')
    with tempfile.TemporaryDirectory() as work:
        shutil.copyfile(dream_read.__file__, Path(work) / 'dream_read.py')
        result = subprocess.run(
            [sys.executable, '-I', '-S', '-B', '-c', _READER],
            cwd=work, input=''.join(f'{m}\n' for m in masks),
            capture_output=True, encoding='ascii', check=True, timeout=60,
        )
    rows = result.stdout.splitlines()
    if result.stderr or len(rows) != len(masks) or any(
        len(row) != 64 or set(row) - {'0', '1'} for row in rows
    ):
        raise ValueError('invalid cold predictions')
    return [list(map(int, row)) for row in rows]
