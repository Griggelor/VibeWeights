"""Reproduce the original studio example from the frozen AW test state."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT/'tests/fixtures/pt11aw/16521-free-16384.npz'
CHECK = 'ec4ca4a73194628b0515466509116762594c435bc3347e3acc410af19362bd44'


def verify_state(path):
    if sha256(path.read_bytes()).hexdigest()!=CHECK:
        raise ValueError('wrong AW test state')


def build(sounds,destination):
    from material11ax import AW, HERE, read
    from vibeweights.campus11au import write

    verify_state(FROZEN)
    if destination.exists():
        raise FileExistsError(destination)

    def cli(script,*args):
        subprocess.run([sys.executable,'-B',ROOT/'scripts'/script,*args],cwd=ROOT,check=True)

    def load(path):
        return json.loads(path.read_bytes())

    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        inputs = tmp/'inputs'
        (inputs/'state').mkdir(parents=True)
        reference = load(AW/'dialog16521.json')
        meta,arrays = read(FROZEN,reference['parent'])
        meta['notes'] = {item['question']:item['op'] for item in reference['lesson'] if item['op']>=0}
        if write(inputs/'state/16521-dialog.npz',meta,arrays)!=reference['extended']:
            raise ValueError('different AW dialogue')
        # Download only the four original digit files. No lecture material.
        from contextlib import chdir
        from sources11av import handwriting
        with chdir(inputs):
            if handwriting()!=load(HERE.parent/'ground11av/aligned.json')['digits']:
                raise ValueError('different MNIST source')
        cli('study11ax.py',inputs,'0',tmp/'out','free')
        file = '16521-free-16384.json'
        old,new = load(HERE/file),load(tmp/'out'/file)
        del old['seconds'],new['seconds']
        if old!=new:
            raise ValueError('different AX transcript')
        cli('workshop11ax.py',inputs,tmp/'out',tmp/'work','--index','0','--mode','free')
        cli('hearing11ay.py',sounds,inputs)
        cli('study11ay.py',inputs,tmp/'work',tmp/'results','0','free')
        if load(tmp/'results/16521-free.json')!=load(HERE.parent/'studio11ay/16521-free.json'):
            raise ValueError('different AY transcript')
        cli('catalog11ay.py',inputs,tmp/'results',sounds/'recordings',destination)
        print('AW, AX, AY replay matched. Studio fixture restored.')


if __name__=='__main__':
    source,destination = map(Path,sys.argv[1:])
    build(source.resolve(),destination.resolve())
