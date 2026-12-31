"""KU: learned choice, explicit price and withdrawal in a detached JV runtime."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
PAIRS = [('blue', 'cyan'), ('red', 'ruby'), ('green', 'jade'), ('gold', 'yellow'),
         ('dog', 'puppy'), ('cat', 'kitten'), ('horse', 'pony'), ('bird', 'eagle')]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def execute(directory, tool, *args):
    return subprocess.check_output([sys.executable, '-I', '-B', '-W', 'error', tool, *args],
                                   cwd=directory, timeout=90)


def inputs(folder, count=2):
    def write(name, rows):
        with (folder/name).open('x', encoding='utf-8') as f:
            for x, y in rows:
                print(json.dumps(dict(text=x, label=str(y))), file=f)
    write('local', [(f'{own} {j}', k) for k, (own, _) in enumerate(PAIRS) for j in range(count)])
    write('remote', [(' '.join([u]+[v]*5), 7-k) for k, (u, v) in enumerate(PAIRS)])


def demo(work):
    folder = work/'teaching'
    folder.mkdir()
    inputs(folder)
    jv = ROOT/'scripts/transfer11jv.py'
    tool = ROOT/'scripts/select11ku.py'
    execute(folder, jv, 'train', 'remote', 'guest')
    execute(folder, jv, 'export', 'guest', 'source.jv')
    execute(folder, jv, 'train', 'local', 'own')
    execute(folder, jv, 'compile', 'own', work/'reference')
    for price, method, changed in [('1', 'full', 8), ('4', 'own', 0)]:
        result = json.loads(execute(folder, tool, 'local', work/price, '--lab', '--price', price,
                                    '--source', 'source.jv'))
        require((result['method'], result['changed_rows'], result['source']) ==
                (method, changed, True), 'unexpected KU choice')
    for file in ('remote', 'source.jv', 'guest', 'own'):
        (folder/file).unlink()
    withdrawal = json.loads(execute(folder, tool, 'local', work/'withdrawn', '--lab', '--price', '1'))
    require(not withdrawal['source'] and withdrawal['method'] == 'own', 'withdrawal failed')
    shutil.rmtree(folder)
    for name in ('1', '4', 'withdrawn'):
        require(sorted(p.name for p in (work/name).iterdir()) == ['head.jo', 'labels.json'],
                'unexpected deployment contents')
    for file in ('head.jo', 'labels.json'):
        expected = (work/'reference'/file).read_bytes()
        for name in ('4', 'withdrawn'):
            require((work/name/file).read_bytes() == expected, 'not identical to local JV')
    shutil.rmtree(work/'reference')
    for file in ('deploy11jv.py', 'portable11jo.py'):
        shutil.copyfile(ROOT/'src/vibeweights'/file, work/file)
    (work/'queries').write_text(''.join(json.dumps(dict(text=v))+'\n' for _, v in PAIRS),
                                encoding='utf-8')
    correct = {}
    for name in ('1', '4', 'withdrawn'):
        raw = execute(work, work/'deploy11jv.py', name, 'queries')
        answers = [json.loads(line)['label'] for line in raw.splitlines()]
        require(answers == list('01234567' if name == '1' else '20000200'), 'wrong detached answers')
        correct[name] = sum(str(i) == value for i, value in enumerate(answers))
    return dict(correct=correct, method_1='full', method_4='own', questions=8,
                identical_after_withdrawal=True)


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        result = demo(Path(work))
    print(json.dumps(result, sort_keys=True))
