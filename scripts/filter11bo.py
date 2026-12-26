"""Second-generation filter. Fit exclusively on the two preceding graphs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from fit11bo import ROOT, PARENT, fit
from study11bo import EVIDENCE, checked, inherited
from bridge11bn import truth
from vibeweights.context11bo import Filter, signals, Bridge


def samples():
    rule, _ = fit()
    if rule != inherited(EVIDENCE/'rule.json'):
        raise ValueError('parent mismatch')
    for corpus, graphs in [('hidden11bn', json.loads(PARENT.read_bytes())['graphs']),
                            ('hidden11bo', checked(EVIDENCE/'decisions.json')[0])]:
        rows = json.loads((ROOT/'tests'/(corpus+'.json')).read_bytes())
        for g in graphs.values():
            b = Bridge(g)
            labels = truth(rows, b.anchors)
            for k in sorted(b.nodes):
                if not k.startswith('en'):
                    label = labels[k]
                    yield signals(b, k), 0 if label == b.nodes[k]['raw'] else 1 if label is None else 2


def train():
    rows = list(samples())
    x = np.asarray([a for a, _ in rows], dtype=float)
    y = np.eye(3)[[b for _, b in rows]]
    w = np.zeros((x.shape[1], 3))
    # Regularized multinomial logistic regression. Fixed Lipschitz step.
    step = 1/(.5 * np.linalg.norm(x, ord=2)**2 + 1)
    estimate = w
    for i in range(600):
        z = x @ estimate
        p = np.exp(z-z.max(axis=1, keepdims=True))
        grad = x.T @ (p/p.sum(axis=1, keepdims=True)-y) + estimate
        update = estimate - step * grad
        estimate = update + (i/(i+3))*(update-w)
        w = update
    model = Filter(tuple(tuple(round(float(v), 7) for v in row) for row in w.T))
    return model, len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    model, examples = train()
    with args.out.open('xb') as f:
        f.write(model.encode()+b'\n')
    print(examples, len(model.encode()), sha256(model.encode()).hexdigest())
