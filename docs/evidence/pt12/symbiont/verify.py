"""Verify the frozen observations and the independent choices, including cold outputs."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import check
import study

ARTIFACTS = dict(
    base='d4816b3f5a2f392d2fbaf923b91076eae594c70e48625ff74af50ce29c3f2aa2',
    instruct='190d37facfbab21b237c9adb29d4a56068dfa5dfbb9e4ea21282e9565e689e8f',
    short='9d492d151f086355cdf947e3cba79b176ce865c03db871c4a7f80c036efed212',
)


def verify():
    for name,value in ARTIFACTS.items():
        data = (study.HERE/(name+'.json')).read_bytes()
        if sha256(data).hexdigest()!=value:
            raise ValueError('host capture mismatch '+name)
    check._test()
    reference = check.verify()
    _,_,old,extra,_ = study.course()
    with tempfile.TemporaryDirectory() as root:
        path = Path(root)
        result = study.study(path)
        if json.loads(json.dumps(result))!=json.loads((study.HERE/'results.json').read_bytes()):
            raise ValueError('replay differs from recorded decisions')
        for pair,answers in reference.items():
            raw = (path/(pair.replace('>','-to-')+'.vw')).read_bytes()
            if study.cold(raw,old+extra)!=answers:
                raise ArithmeticError('independent selection mismatch '+pair)
    print('PT12 checked,',sum(map(len,reference.values())),'independently selected and recovered')


if __name__=='__main__':
    verify()
