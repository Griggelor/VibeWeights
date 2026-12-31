"""KO demonstrator. Only subprocesses using the offline kit and temporary data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
WORDS = [('blue', 'cyan', 'aqua'), ('red', 'ruby', 'fire'),
         ('green', 'jade', 'leaf'), ('gold', 'yellow', 'sun')]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def execute(directory, tool, *args):
    return subprocess.check_output([sys.executable, '-I', '-B', '-W', 'error', tool, *args],
                                   cwd=directory, timeout=90)


def inputs(directory):
    def write(name, rows):
        with (directory/name).open('x', encoding='utf-8') as stream:
            for x, label in rows:
                print(json.dumps(dict(text=x, label=str(label))), file=stream)
        return directory/name

    def batch(name, slot, offset):
        return write(name, [(' '.join([w[slot]] + [str(i + offset)] * 3), k)
                            for k, w in enumerate(WORDS) for i in range(2)])

    initial = batch('initial', 0, 0)
    lessons = [batch(f'lesson{i}', slot, 10 * (slot if slot else 3+i))
               for i, slot in enumerate([1, 0, 0, 2, 0, 0, 0, 0, 0])]
    write('A', [(' '.join(w)+' 100', 3-k) for k, w in enumerate(WORDS)])
    write('B', [(word, k) for k, word in enumerate(('plane', 'car', 'tent', 'office'))])
    return initial, lessons


def demo(root):
    data = root/'lessons'
    data.mkdir()
    initial, lessons = inputs(data)
    jv = ROOT/'scripts/transfer11jv.py'
    for bank in ('A', 'B'):
        execute(data, jv, 'train', bank, bank+'.state')
        execute(data, jv, 'export', bank+'.state', bank+'.jv')
    args = [p for f in lessons for p in ('--lesson', f)]
    report = json.loads(execute(data, ROOT/'scripts/live11ko.py', initial, root/'final', '--lab',
                               '--lag', '2', '--source', 'A.jv', '--source', 'B.jv',
                               '--switch', '4', '--withdraw', '8', *args))

    require([s['mode'] for s in report['steps']] ==
            ['initial_probe', 'waiting', 'waiting', 'positive', 'initial_probe',
             'waiting', 'waiting', 'retired', 'withdrawn'], 'wrong action sequence')
    require([s['learned'] for s in report['steps']] == [0, 0, 0, 1, 2, 3, 4, 5, 6]
            and report['tail'] == 2 and report['learned_per_class'] == 20,
            'unexpected feedback clock')
    require(report['totals'] == dict(n=72, local=58, correct=64, repairs=6, harms=0,
                                     uses=8, checks=24, probes=16), 'wrong KO accounting')
    (data/'all').write_bytes(b''.join(p.read_bytes() for p in [initial, *lessons]))
    execute(data, jv, 'train', 'all', 'native')
    execute(data, jv, 'compile', 'native', root/'reference')
    shutil.rmtree(data)
    require(sorted(p.name for p in (root/'final').iterdir()) == ['head.jo', 'labels.json'],
            'unexpected deployment files')
    for file in ('head.jo', 'labels.json'):
        require((root/'reference'/file).read_bytes() == (root/'final'/file).read_bytes(),
                'residual donor effect or missing local teaching')
    shutil.rmtree(root/'reference')
    for file in ('deploy11jv.py', 'portable11jo.py'):
        shutil.copyfile(ROOT/'src/vibeweights'/file, root/file)
    (root/'requests').write_text(''.join(json.dumps(dict(text=w[2]))+'\n' for w in WORDS),
                                 encoding='utf-8')
    results = execute(root, root/'deploy11jv.py', 'final', 'requests')
    require([json.loads(line)['label'] for line in results.splitlines()] == list('0123'),
            'wrong detached local predictions')
    return report


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        result = demo(Path(work))
    print(json.dumps(result, sort_keys=True))
