"""Incremental expert ordering and single-transaction controls."""
import argparse
import json
from pathlib import Path
from random import Random

import numpy as np

import experts11jg as base
from vibeweights import experts11jg as jg, portable11jg as wire
from vibeweights.purchase11jr import rankings, purchase, replace_local, SIZES

FIRST = {'uci': 27816, 'fashion': 27824, 'kmnist': 27832}


def school(seed, x, y, exam, truth):
    indices = [Random(f'jr-{seed}-{k}').sample(np.flatnonzero(y == k).tolist(), 83)
               for k in range(10)]
    block = x[indices]
    if len(set(map(bytes, np.vstack((block.reshape(830, -1), exam))))) != 830+len(exam):
        raise ValueError('duplicate split')

    def part(start, end):
        return block[:, start:end].reshape(-1, x.shape[1]), np.repeat(np.arange(10), end-start)

    def supplier(query):
        return tuple(jg.teach(query, group) for group in (block[:, :24], block[:, 24:48]))

    observations, matrix = jg.observe(part(54, 57), part(57, 77))
    orders = rankings(seed, matrix)
    before = jg.local(*part(54, 77))
    later = part(77, 83)
    result = dict(seed=seed, early=base.digest(observations.tobytes()), confusion=matrix.tolist(),
                  orders=orders, arms={})
    selected = {}

    def deploy(name, duties, policy):
        committed = []

        def observe(answers):
            if len(answers) != 60 or committed:
                raise ValueError('incomplete or repeated feedback')
            committed.append(base.digest(answers))
            return later[1]

        packet, history = purchase(before, duties, later[0], observe, supplier, policy)
        selected[name] = packet
        result['arms'][name] = dict(steps=history, cost=sum(r['bytes'] for r in history),
                                    count=len(wire.decode(packet, b'JG1D')[1]),
                                    first=committed[0] if committed else None)

    for policy in ('adaptive', 'strict'):
        deploy(policy, orders['ranked'], policy)
    deploy('local', (), 'once')
    deploy('jg', orders['jg'], 'once')
    for ranking in ('ranked', 'cycle', 'random'):
        for size in SIZES:
            deploy(ranking+str(size), orders[ranking][:size], 'once')
    for policy in ('adaptive', 'strict'):
        n = result['arms'][policy]['count']
        if selected[policy] != selected['ranked'+str(n)]:
            raise ArithmeticError('incremental composition drift')

    after = jg.local(*part(54, 83))
    heads = {}
    for name, packet in selected.items():
        for key, head in [('before', packet), ('after', replace_local(packet, after))]:
            record = dict(bytes=len(head), head=base.digest(head))
            result['arms'][name][key] = record
            heads.setdefault(head, []).append(record)
    routes = base.isolated(list(heads), exam)
    for targets, route in zip(heads.values(), routes, strict=True):
        stats = base.metrics(truth, route, matrix)
        for obj in targets:
            obj.update(stats)
    for stage in ('before', 'after'):
        if len({result['arms'][r+'45'][stage]['trace'] for r in ('ranked', 'cycle', 'random')}) != 1:
            raise ArithmeticError('full budget mismatch')
    return result


def run(folder=None):
    if folder is None:
        name, data = 'uci', base.load(None)
    else:
        import panels11ji
        name, *data = panels11ji.load(folder, 'jr')
    seed = FIRST[name]
    return dict(name=name, version=1, size=len(data[-1]), schools=[school(i, *data)
                                                                for i in range(seed, seed+8)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?')
    print(json.dumps(run(parser.parse_args().folder), sort_keys=True, separators=(',', ':')))
