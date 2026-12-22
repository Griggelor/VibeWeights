"""Synthetic counterfactual bench. Full trajectories never leave the teacher."""
import json
import numpy as np
from vibeweights.action11ah import Readout


def pair(scene, trial):
    # A horizontal freely sliding puck, observed after an impulse. Kinetic friction
    # slows the puck until rest. Both directions share the same final visible image.
    rng = np.random.default_rng([81071,scene,trial])
    center = rng.uniform(-.08,.08)
    speed = rng.uniform(.26,.64)
    drag = .48
    base = np.random.default_rng([81070,scene]).uniform(0,20,(16,96))
    row = 5+scene%6
    radius = 2+trial%2
    y,x = np.indices(base.shape)
    tool = int(rng.integers(2))
    for sign in (-1,1):
        times = np.arange(-23,1)/40.
        pos = center+sign*(speed*times-.5*drag*times**2)
        rest = center+sign*speed**2/(2*drag)
        if max(abs(pos).max(),abs(rest)) >= .9:
            raise ValueError('puck out of bounds')
        frames = np.stack([base+190*((x-(47.5+48*p))**2+(y-row)**2<=radius**2) for p in pos])
        # Teacher policies depend on the *future* resting zone and speed class.
        zone = int(rest>.18)-int(rest<-.18)
        action = {-1:'push_right',0:'pick_up',1:'push_left'}[zone]
        second = 'wait' if speed>.45 else 'store'
        history = (tool, sign)
        yield frames,history,(sign,zone,action,(action,second))


def representation(frames):
    # Background removal and positions are derived from pixels only.
    mass = np.maximum(0,frames-30).sum(axis=1)
    x = (mass @ np.arange(96))/mass.sum(1)
    return np.array([x[-1], x[-1]-x[0], x[-1]-x[-9], x[-9]-x[-17]])


def run():
    data = [(scene,*r) for scene in range(24) for i in range(18) for r in pair(scene,i)]
    train = [r for r in data if r[0]<16]
    test = [r for r in data if r[0]>=16]
    for a,b in zip(test[::2],test[1::2]):
        if not np.array_equal(a[1][-1],b[1][-1]) or a[3][0]==b[3][0]:
            raise ValueError('invalid intervention')
    labels = [sorted(set(r[-1][j] for r in train)) for j in range(4)]
    y = np.hstack([np.eye(len(v))[[v.index(r[-1][j]) for r in train]] for j,v in enumerate(labels)])
    def features(group,mode):
        if mode=='history':
            return np.array([r[2] for r in group])
        if mode=='still':
            return np.array([representation(r[1][-1:].repeat(24,axis=0)) for r in group])[:,:1]
        return np.stack([representation(r[1]) for r in group])
    counts = {}
    for mode in ('still','history','movie'):
        out = Readout().fit(features(train,mode),y).scores(features(test,mode))
        parts = np.split(out,np.cumsum(list(map(len,labels)))[:-1],axis=1)
        hits = np.array([[labels[j][p]==r[-1][j] for j,p in enumerate(indices)]
                         for r,indices in zip(test,zip(*(a.argmax(1) for a in parts)))])
        counts[mode] = dict(hits=hits.sum(0).tolist(),paired=(hits[::2]&hits[1::2]).sum(0).tolist())
    return dict(train=len(train),test=len(test),rooms=[16,8],scores=counts)


if __name__ == '__main__':
    print('PT11AJ BENCH '+json.dumps(run(),separators=(',',':')))
