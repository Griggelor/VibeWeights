"""Reproduce the detached study from immutable observation files."""
from hashlib import sha256
import json
from pathlib import Path

import experiment as e
import selfstudy
from vibeweights import reason12 as r


def verify():
    hashes = json.loads((e.HERE/'captures.json').read_bytes())
    for name,value in hashes.items():
        if sha256((e.HERE/name).read_bytes()).hexdigest()!=value:
            raise ValueError('capture changed '+name)
    hosts = {name:e.read(name) for name in e.HOSTS}
    full = e.evaluate(hosts)
    expected = json.loads((e.HERE/'results.json').read_bytes())
    if full!=expected:
        raise ValueError('replay mismatch')
    repeated = dict(hosts)
    for name in ('base','instruct'):
        repeated[name] = e.read(name,e.HERE/'repeat')
    again = e.evaluate(repeated,include_mlp=False)
    for op in e.OPS:
        for host in e.HOSTS:
            del expected[op]['arms'][host]['neural']
    if expected!=again:
        raise ValueError('repeated Qwen3 inference changed main results')
    print('Three host panels and two repeated small hosts checked')
    records = selfstudy.practice_all(hosts)
    if r.encode(records)!= (e.HERE/'practice.json').read_bytes().strip():
        raise ValueError('one-bit feedback replay mismatch')
    print(len(records),'practice trajectories, including shared no-host controls')


if __name__=='__main__':
    verify()
