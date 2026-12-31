"""Refuse altered inventories, contradictory scores and altered pairing on private copies."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy

HERE=Path(__file__).resolve().parent
validation=runpy.run_path(str(HERE/'verify.py'))


def reject(call,*args):
    try:
        call(*args)
    except ValueError:
        return
    raise AssertionError('accepted altered input')


def inventory():
    validate=validation['validate']
    validate(HERE)
    items=validation['FILES']
    with TemporaryDirectory() as work:
        root=Path(work)
        for key in items|{'index.json'}:
            (root/key).write_bytes((HERE/key).read_bytes())
        validate(root)
        for key in sorted(items):
            copy=root/key
            source=copy.read_bytes()
            copy.unlink()
            reject(validate,root)
            copy.write_bytes(source+b' ')
            reject(validate,root)
            copy.write_bytes(source)
        (root/'unknown.json').write_bytes(b'{}')
        reject(validate,root)
    print('Inventory rejected',2*len(items)+1,'changes')


def decisions():
    for key in ('jc','jd','jh'):
        verifier=runpy.run_path(str(HERE/f'verify_{key}.py'))
        body=json.loads((HERE/(key+'.json')).read_bytes())
        row=body['rows'][0]
        for field in ('size','published'):
            damaged=deepcopy(body)
            damaged[field]+=1
            reject(verifier['check'],verifier['wire'](damaged)+b'\n')
        damaged=deepcopy(body)
        index=3 if key=='jh' else 4
        damaged['rows'][0][index][0][0]+=1
        reject(verifier['check'],verifier['wire'](damaged)+b'\n')
        if key!='jd':
            swapped=deepcopy(body)
            swapped['rows'][0],swapped['rows'][1]=swapped['rows'][1],row
            reject(verifier['check'],verifier['wire'](swapped)+b'\n')
        print(key,'altered score, manifest and checks rejected',flush=True)


if __name__=='__main__':
    inventory()
    decisions()
