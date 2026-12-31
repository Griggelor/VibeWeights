"""Integration replay. No test cases or prediction targets are read."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from random import Random
import re
import runpy
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
CLI = HERE.parents[3]/'scripts/transfer11jv.py'
ref = runpy.run_path(str(HERE/'verify_js.py'))


def examples(folder):
    def read(name):
        data = (folder/name).read_bytes()
        if sha256(data).hexdigest()!=ref['FILES'][name]:
            raise ValueError('unexpected training inputs')
        return data.decode('utf-8')
    units = {k:[] for k in json.loads(read('categories.json'))}
    used = set()
    for entry in csv.DictReader(io.StringIO(read('train.csv'))):
        terms = re.findall('[a-z0-9]+',entry['text'].lower())
        if not terms:
            continue
        key = sha256(ref['jo']['encode'](terms).tobytes()).digest()
        if key not in used:
            units[entry['category']].append(entry['text'])
            used.add(key)
    return list(units.values())


def rebuild(folder,groups,school):
    def cli(*args):
        return subprocess.check_output([sys.executable,'-I','-B','-W','error',CLI,*args],
                                       cwd=folder,timeout=120).decode().strip()
    slots = [Random(f"js-{school['seed']}-{k}").sample(range(len(block)),32)
             for k,block in enumerate(groups)]
    if sha256(ref['jo']['wire'](slots)).hexdigest()!=school['split']:
        raise ValueError('different school')
    def write(filename,first,stop):
        with (folder/filename).open('x',encoding='utf-8') as f:
            for k,ids in enumerate(slots):
                for i in ids[first:stop]:
                    f.write(json.dumps(dict(text=groups[k][i],label=f'class{k:03}'))+'\n')
    def compile_check(state,record):
        root = folder/(state+'_head')
        cli('compile',state,root)
        data = (root/'head.jo').read_bytes()
        if (len(data)!=630796 or data[:12]!=struct.pack('<4sII',b'JO01',77,2048)
                or sha256(data[12:]).hexdigest()!=record['weights']):
            raise ValueError('different deployment weights for '+state)
    keys = []
    for i,first in enumerate((0,10)):
        write('data'+str(i),first,first+10)
        cli('train','data'+str(i),'source'+str(i))
        keys.append(cli('export','source'+str(i),'package'+str(i)))
    write('start',20,24)
    write('later',20,32)
    cli('train','start','own')
    cli('add','own','package0','initial','--same-classes')
    cli('add','initial','package1','joint','--same-classes')
    ref_case = school['cases'][0]
    compile_check('joint',ref_case['before']['scores']['optimal'])
    cli('retrain','joint','later','revised')
    compile_check('revised',ref_case['after']['scores']['optimal'])
    cli('remove','revised',keys[0],'single')
    cli('remove','revised',keys[1],'other')
    compile_check('single',ref_case['single'])
    compile_check('other',ref_case['other'])
    cli('remove','single',keys[1],'local')
    compile_check('local',ref_case['none'])
    cli('train','later','independent')
    if (folder/'independent').read_bytes()!=(folder/'local').read_bytes():
        raise ValueError('residual donor after full withdrawal')
    print(school['seed'],'five exact deployments and local state OK',
          'donor bytes',*( (folder/('package'+str(i))).stat().st_size for i in range(2)),flush=True)


if __name__=='__main__':
    groups = examples(Path(sys.argv[1]))
    for school in json.loads((HERE/'js.json').read_bytes())['schools']:
        with TemporaryDirectory() as d:
            rebuild(Path(d),groups,school)
