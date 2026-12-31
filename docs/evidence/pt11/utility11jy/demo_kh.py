"""Synthetic KG/KH lifecycle. All generated data stay inside a temporary directory."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
WORDS = [('blue', 'cyan', 'aqua'), ('red', 'ruby', 'fire'),
         ('green', 'jade', 'leaf'), ('gold', 'yellow', 'sun')]
OTHER = ['plane', 'car', 'tent', 'office']


def run(folder, script, *args):
    return subprocess.check_output([sys.executable, '-I', '-B', '-W', 'error', script, *args],
                                   cwd=folder, timeout=60)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write(path, records):
    with path.open('x', encoding='utf-8') as f:
        for record in records:
            print(json.dumps(record), file=f)


def demo(work):
    folder = work/'unterricht'
    folder.mkdir()
    jv = ROOT/'scripts/transfer11jv.py'
    kh = ROOT/'scripts/feedback11kh.py'
    initial = [dict(text=f'{w[0]} {i}', label=str(k)) for k, w in enumerate(WORDS) for i in range(2)]
    extra = [dict(text=f'{w[1]} {i}', label=str(k)) for k, w in enumerate(WORDS) for i in range(10,14)]
    write(folder/'first', initial)
    write(folder/'new', extra)
    write(folder/'all', initial+extra)
    write(folder/'reverse', reversed(initial))
    write(folder/'later', reversed(extra))
    write(work/'questions', (dict(text=w[2]) for w in WORDS))
    keys = {}
    for line in ('A', 'B'):
        records = [dict(text=' '.join(row) if (k < 2) == (line == 'A') else OTHER[k],
                        label=f'remote-{3-k}') for k, row in enumerate(WORDS)]
        write(folder/line, records)
        run(folder, jv, 'train', line, line+'.state')
        keys[line] = run(folder, jv, 'export', line+'.state', line+'.jv').decode().strip()
    run(folder, jv, 'train', 'all', 'reference')
    run(folder, jv, 'compile', 'reference', work/'native')

    def make(name, sources):
        files = ['reverse', 'later'] if name == 'swapped' else ['first', 'new']
        options = [item for key in sources for item in ('--source', key+'.jv')]
        record = json.loads(run(folder, kh, *files, work/name, '--lab', *options))
        require(sorted(record['sources']) == sorted(keys[k] for k in sources), 'wrong donor set')
        require(record['head'] == sha256((work/name/'head.jo').read_bytes()).hexdigest(),
                'wrong exported head')
        return record

    pair = make('pair', 'AB')
    require(pair == make('swapped', 'BA'), 'irrelevant order changed result')
    require(pair['path'] == 'pair' and pair['changed_rows'] == 4, 'missing transfer')
    require((pair['extra_fixed'], pair['extra_lost']) == (16, 0), 'wrong training effects')
    policies = dict(zip(pair['sources'], pair['policy'], strict=True))
    require(policies == {keys['A']:'half', keys['B']:'quarter'}, 'wrong policy binding')

    # Each withdrawal sees only its retained bank, no old state or joint decision.
    for path in folder.glob('*.state'):
        path.unlink()
    isolated = work/'isolated'
    isolated.mkdir()
    for item in ('first', 'new'):
        shutil.copyfile(folder/item, isolated/item)
    for line in ('A', 'B'):
        packet = line+'.jv'
        shutil.copyfile(folder/packet, isolated/packet)
        result = json.loads(run(isolated, kh, 'first', 'new', work/line, '--lab', '--source', packet))
        require(result['path'] == 'single' and result['sources'] == [keys[line]], 'wrong withdrawal')
        (isolated/packet).unlink()
    shutil.rmtree(folder)
    local = json.loads(run(isolated, kh, 'first', 'new', work/'local', '--lab'))
    require(local['path'] == 'local' and local['changed_rows'] == 0 and not local['sources'],
            'residual donor')
    shutil.rmtree(isolated)
    for filename in ('head.jo', 'labels.json'):
        for original, restored in [('pair','swapped'), ('native','local')]:
            require((work/original/filename).read_bytes() == (work/restored/filename).read_bytes(),
                    'different model after replay')

    for name in ('deploy11jv.py', 'portable11jo.py'):
        shutil.copyfile(ROOT/'src/vibeweights'/name, work/name)
    results = {}
    for name, expected in [('pair', '0123'), ('A', '0100'), ('B', '0023'), ('local', '0000')]:
        require(sorted(p.name for p in (work/name).iterdir()) == ['head.jo','labels.json'],
                'unexpected deployment data')
        output = run(work, work/'deploy11jv.py', name, 'questions')
        labels = [json.loads(line)['label'] for line in output.splitlines()]
        require(labels == list(expected), f'unexpected isolated answers for {name}')
        results[name] = sum(label == str(i) for i, label in enumerate(labels))
    return dict(correct=results, questions=4, changed_rows=pair['changed_rows'],
                new_fixed=pair['extra_fixed'], new_lost=pair['extra_lost'],
                policy_A=policies[keys['A']], policy_B=policies[keys['B']], head=pair['head'])


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        result = demo(Path(work))
    print(json.dumps(result, sort_keys=True))
