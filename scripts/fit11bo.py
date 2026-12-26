"""Acquire a query policy from PT11BN. No BO table or word list used."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from bridge11bn import truth
from vibeweights.bridge11bn import Bridge
from vibeweights.strategy11bo import Rule, cues

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT/'docs/evidence/pt11/feedback11bn/decisions.json'


def loss(value, target):
    return 0 if value == target else 1 if value is None else 5


def fit():
    parent = PARENT.read_bytes().replace(b'\r\n', b'\n')
    if sha256(parent).hexdigest() != '6326b7fcfa2b5306840ca202691148ec5369ade84dc234e63729414563a9bff3':
        raise ValueError('different parent')
    data = json.loads(parent)
    raw = (ROOT/'tests/hidden11bn.json').read_bytes().replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != data['test']:
        raise ValueError('different lessons')
    rows = json.loads(raw)
    features, values = [], []
    for graph in data['graphs'].values():
        b = Bridge(graph)
        labels = truth(rows, b.anchors)
        for key in sorted(k for k in b.nodes if k.startswith('en')):
            for p in sorted(b.links[key]):
                features.append(cues(b, key, p))
                values.append(loss(b.baseline(p), labels[p]) - loss(labels[key], labels[p]))
    x = np.asarray(features, dtype=float)
    weights = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ values)
    return Rule(tuple(round(float(w), 8) for w in weights)), len(values)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rule, count = fit()
    with args.out.open('x') as out:
        json.dump({'weights': rule.weights, 'links': count, 'format': 'value-1'}, out, indent=2)
        out.write('\n')
    print(count, len(rule.encode()), sha256(rule.encode()).hexdigest())
