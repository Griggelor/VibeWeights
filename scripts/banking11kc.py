"""Reproduce the registered KC development trial using the JV and KC CLIs."""
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if __name__ == '__main__':
    sys.path[:0] = [str(HERE), str(HERE.parent/'src')]

from banking11js import FILES
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


def texts(folder):
    def read(name):
        blob = (folder/name).read_bytes()
        if sha256(blob).hexdigest() != FILES[name]:
            raise ValueError('unexpected Banking77 release')
        return blob.decode('utf-8')
    names = json.loads(read('categories.json'))
    seen = set()
    for split in ('train.csv', 'test.csv'):
        groups = {k: [] for k in names}
        for item in csv.DictReader(StringIO(read(split), newline='')):
            text = item['text']
            if re.search('[a-z0-9]', text.lower()) is None:
                continue
            key = sha256(io.encode(text).astype('<i4').tobytes()).digest()
            if key not in seen:
                groups[item['category']].append(text)
                seen.add(key)
        yield list(groups.values())


def school(root, train, exam, seed):
    def run(cli, *args, expected=0):
        proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', HERE/cli, *args],
                              cwd=root, capture_output=True, timeout=120)
        if proc.returncode != expected or (not expected and proc.stderr):
            raise RuntimeError(f'{cli} {args[0]} failed: {proc.returncode} {proc.stderr!r}')
        return proc.stdout

    def kc(*args, expected=0):
        return run('revision11kc.py', *args, expected=expected)

    def transfer(*args):
        return run('transfer11jv.py', *args)

    def write(name, rows):
        with (root/name).open('xb') as f:
            for row in rows:
                f.write(io.wire(row)+b'\n')

    slots = [Random(f'kc-{seed}-{k}').sample(range(len(block)), 32)
             for k, block in enumerate(train)]
    write('queries', (dict(text=text) for block in exam for text in block[:16]))
    labels = [f'class{k:03}' for k in range(77)]
    packages = {}
    for school_name, offset, n in [('A4', 0, 4), ('A10', 0, 10), ('B10', 10, 10),
                                   ('B1', 10, 1), ('L4', 20, 4), ('L12', 20, 12)]:
        path = school_name+'.jsonl'
        write(path, (dict(text=block[i], label=labels[k]) for k, block in enumerate(train)
                     for i in slots[k][offset:offset+n]))
        transfer('train', path, school_name)
        if not school_name.startswith('L'):
            package = school_name+'.jv'
            key = transfer('export', school_name, package).decode().strip()
            packages[school_name] = dict(key=key, size=(root/package).stat().st_size)

    steps = []
    statuses = {}

    def check(index, parent, local, *donors):
        state = f's{index}'
        status = json.loads(kc('status', state))
        statuses[index] = status
        kc('snapshot', state, state+'.jv')
        kc('compile', state, state+'.head')
        result = transfer('predict', state+'.head', 'queries')
        # Fresh JV build from exactly the intended sources in reverse order.
        reference = jv.Receiver.load(root/local)
        for donor in reversed(donors):
            reference = reference.add(root/(donor+'.jv'), same_classes=True)
        reference.save(root/(state+'.reference'))
        folder = root/(state+'.clean')
        reference.compile(folder)
        head = root/(state+'.head')
        snapshot = (root/(state+'.jv')).read_bytes()
        if (snapshot != (root/(state+'.reference')).read_bytes()
                or any((folder/f).read_bytes() != (head/f).read_bytes()
                       for f in ('head.jo', 'labels.json'))
                or result != io.predict(folder, root/'queries')):
            raise ValueError(f'JV reference diverged at {seed} step {index}')
        answers = [labels.index(json.loads(line)['label']) for line in result.splitlines()]
        if len(answers) != 1232:
            raise ValueError('incomplete answers')
        steps.append(dict(parent=parent, active=[local, *donors], answers=answers,
                          snapshot=io.digest(snapshot), revision_bytes=(root/state).stat().st_size,
                          status=status, head=io.digest((head/'head.jo').read_bytes()),
                          deploy_bytes=sum((head/f).stat().st_size for f in ('head.jo','labels.json'))))

    def token(index, line):
        return statuses[index][line]['token']

    kc('init', 'L4', 's0')
    check(0, None, 'L4')
    kc('put', 's0', 'A', 'new', 'A4.jv', 's1', '--same-classes')
    check(1, 0, 'L4', 'A4')
    kc('put', 's1', 'B', 'new', 'B10.jv', 's2', '--same-classes')
    check(2, 1, 'L4', 'A4', 'B10')
    kc('put', 's2', 'copy', 'new', 'A4.jv', 'blocked', '--same-classes', expected=3)
    if (root/'blocked').exists():
        raise ValueError('copy published')
    kc('put', 's2', 'A', token(1, 'A'), 'A10.jv', 's3', '--same-classes')
    check(3, 2, 'L4', 'A10', 'B10')
    kc('put', 's3', 'B', token(2, 'B'), 'B1.jv', 's4', '--same-classes')
    check(4, 3, 'L4', 'A10', 'B1')
    kc('retrain', 's4', token(0, 'local'), 'L12.jsonl', 's5')
    check(5, 4, 'L12', 'A10', 'B1')
    kc('put', 's5', 'B', token(4, 'B'), 'B10.jv', 's6', '--same-classes', '--restore')
    check(6, 5, 'L12', 'A10', 'B10')
    kc('drop', 's6', 'A', token(3, 'A'), 's7')
    check(7, 6, 'L12', 'B10')
    kc('drop', 's7', 'B', token(6, 'B'), 's8')
    check(8, 7, 'L12')
    kc('drop', 's6', 'B', token(6, 'B'), 's9')
    check(9, 6, 'L12', 'A10')
    kc('put', 's8', 'A', token(7, 'A'), 'A10.jv', 's10', '--same-classes', '--restore')
    check(10, 8, 'L12', 'A10')
    kc('retrain', 's10', token(5, 'local'), 'L4.jsonl', 's11', '--restore')
    check(11, 10, 'L4', 'A10')
    kc('drop', 's11', 'A', token(10, 'A'), 's12')
    check(12, 11, 'L4')
    return dict(seed=seed, split=io.digest(io.wire(slots)), packages=packages,
                rejected_copies=1, steps=steps)


def run(folder):
    train, exam = texts(folder)
    schools = []
    for seed in range(80000, 80004):
        with TemporaryDirectory() as work:
            schools.append(school(Path(work), train, exam, seed))
        print(f'{seed} OK', file=sys.stderr, flush=True)
    return dict(schema='vw-banking-kc-1', files=FILES, schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: banking11kc.py BANKING_DIRECTORY')
    sys.stdout.buffer.write(io.wire(run(Path(sys.argv[1])))+b'\n')
