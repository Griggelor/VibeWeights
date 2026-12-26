"""Restart check with the original 378 decisions, plus actual Studio JSON lines."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from study11bc import ROOT, DATA, BA, BB, parent


def read(path):
    return json.loads(path.read_bytes())


def original():
    az = DATA / 'weights11az'
    q = read(az / 'questions.json')
    extra = read(BA / 'exam.json')
    more = read(BA / 'followup.json')
    words = sum([q[k] for k in ('a', 'b', 'motion', 'fresh')], [])
    words += list(read(az / 'english.json').values()) + extra['old'] + sum(extra['quantum'], [])
    words += more['old'] + more['quantum']
    expected = read(BA / 'followup-results.json')['runs'][0]['predictions']['restart']
    if len(words) != 378 or len(expected) != 378:
        raise ValueError('Wrong controls')
    with tempfile.TemporaryDirectory() as td:
        for path in (BA / 'protected.json', BB / 'extension.json', ROOT / 'scripts/lab11bb.py',
                     ROOT / 'src/vibeweights/compiler11bb.py', ROOT / 'src/vibeweights/child11ba.py'):
            shutil.copyfile(path, Path(td) / path.name)
        request = dict(texts=words, challenge=[], points=[], states=[], future=[])
        p = subprocess.run([sys.executable, '-I', '-S', '-B', '-X', 'utf8', 'lab11bb.py', '--worker'],
                           input=json.dumps(request), text=True, capture_output=True, timeout=30,
                           cwd=td, check=True)
    observed = json.loads(p.stdout)['labels']
    if observed != expected:
        raise ValueError('Changed BB decision')
    return len(observed)


def conversation():
    with tempfile.TemporaryDirectory() as td:
        def chat(messages):
            # Neither a media bundle nor the training & evaluation scripts are used.
            cmd = [sys.executable, '-B', '-X', 'utf8', str(ROOT/'scripts/studio11ay.py'),
                   '--questions', '--personal', td]
            import os
            env = dict(os.environ, PYTHONPATH=str(ROOT/'src'), PYTHONNOUSERSITE='1')
            proc = subprocess.run(cmd, input=''.join(json.dumps(x)+'\n' for x in messages),
                                  text=True, encoding='utf-8', cwd=td, env=env, timeout=30,
                                  check=True, capture_output=True)
            return [json.loads(line) for line in proc.stdout.splitlines()]
        q, a, b, saved = chat(['Wie weit fährt der Wagen in 3 Sekunden ohne Halt?',
                                'Angabe tempo 2 m/s', 'Korrektur halt 1 s', 'Merken'])
        restored, revoked = chat(['Öffnen', 'Widerruf'])
        final, = chat(['Öffnen'])
        if (q.get('field'), a.get('value'), b.get('value'), saved['kind'], restored.get('value'),
                revoked['kind'], final['kind'], list(Path(td).iterdir())) != (
                'tempo', 6, 2, 'info', 2, 'info', 'unknown', []):
            raise RuntimeError('Persistence or revocation')
        return dict(processes=3, field=q['field'], first=a['value'], correction=b['value'],
                    restart=restored['value'], revoked=final['kind'], files_left=0)


def run():
    checkpoint = parent()[2]
    result = dict(checkpoint=checkpoint, unchanged=original(), studio=conversation())
    if parent()[2] != checkpoint:
        raise ValueError('Changed parent')
    return result


if __name__ == '__main__':
    print(json.dumps(run()))
