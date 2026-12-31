"""Verify the KK–KW file inventory and the standard-library evidence trail."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def inventory():
    raw = (HERE/'index.json').read_bytes()
    record = json.loads(raw)
    if (record.get('schema')!='vw-inventory-kk-1' or type(record['published']) is not int
            or record['published']!=0 or not record['files']
            or (json.dumps(record,sort_keys=True,indent=2)+'\n').encode()!=raw):
        raise ValueError('invalid KK inventory')
    for name,expected in record['files'].items():
        path = (ROOT/name).resolve(strict=True)
        if path.relative_to(ROOT).as_posix()!=name or path==HERE/'index.json':
            raise ValueError('invalid path')
        data = path.read_bytes()
        if [len(data),sha256(data).hexdigest()] != expected:
            raise ValueError('changed file '+name)
    for field in ('kk','kl','km','kq','kr','ks','kt','kw','banking11kn','kp_uci','kp_fashion','kp_kmnist'):
        if (HERE/(field+'.json')).relative_to(ROOT).as_posix() not in record['files']:
            raise ValueError('incomplete archive')
    print('PT11KK–KW inventory OK',len(record['files']),'files')


def call(name, *args, save=None):
    cmd = [sys.executable,'-I','-S','-B','-W','error',str(HERE/name),*map(str,args)]
    raw = subprocess.check_output(cmd,cwd=ROOT,timeout=180)
    if save is not None:
        if raw!=save.read_bytes():
            raise ValueError('different replay '+name)
    else:
        print(name,len(raw),sha256(raw).hexdigest())


def check():
    inventory()
    call('verify_km.py',HERE/'km.json',HERE)
    call('test_kt.py')
    call('choice_kt.py',HERE,save=HERE/'kt.json')
    call('verify_kt.py',HERE/'kt.json',HERE)
    for name in ('kl','km','kp','kq','kr','ks','kt','kv'):
        call('report_'+name+'.py')
    call('overlap.py')
    print('Archive checks passed. Raw input reconstruction is a separate workflow.')


if __name__ == '__main__':
    check()
