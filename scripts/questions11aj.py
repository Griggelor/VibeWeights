"""Run PT11AJ on the separately supplied EPFL archive."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from episodes11ah import capture
from vibeweights.questions11aj import run

def viewpoints(pairs):
    """Match events among different recordings of the same action, across cameras."""
    import numpy as np
    from vibeweights.action11ah import feature
    scenes = pairs['test']
    y = np.array([s[0] for s in scenes])
    # Permute the gallery to remove the source order as an alignment signal.
    perm = np.random.default_rng(1160).permutation(len(y))
    def features(j):
        a = np.stack([feature(s[j][:20])[0] for s in scenes])
        return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-8)
    sim = features(1)@features(2)[perm].T
    match = sim.argmax(1)
    constrained = np.where(y[:,None] == y[perm],sim,-np.inf).argmax(1)
    return dict(n=len(y), correct=int((perm[match] == np.arange(len(y))).sum()),
                same_class=int((y[perm[match]] == y).sum()), supplied_class=int((perm[constrained] == np.arange(len(y))).sum()),
                classes=len(set(y)))


if __name__ == '__main__':
    rows, pairs, labels = capture(sys.argv[1])
    payload = json.dumps(dict(run(rows, pairs, labels), viewpoints=viewpoints(pairs)), sort_keys=True, separators=(',', ':'), allow_nan=False)
    if len(('PT11AJ ASK ' + payload).encode('utf-8')) >= 9000:
        raise ValueError('PT11AJ output exceeds 9 KB')
    print('PT11AJ ASK ' + payload)
