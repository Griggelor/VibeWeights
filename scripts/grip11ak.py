"""Forecast measured gripper position from two synchronized cameras, no future input."""
import hashlib
import json
import numpy as np
from vibeweights.action11ah import Readout

FILES = {'states.parquet': '579ad57e2454359fa9f2c0e83525991bd2e0305b7b2914d0b1181da3c6ad9949',
         'side.mp4': '3b0f30282b21764fad29d46f4133e66e303dfcb95803510c790ca53dfd2bfe50',
         'up.mp4': '73d93dae2091cb1b11995d17c34f67c1ec18db005e70acdf896d2307b47406d1'}
H = 12


def windows(ids, frames):
    result = []
    for i in range(50):
        ix = np.flatnonzero(ids == i)
        if len(ix) < 100 or not np.array_equal(frames[ix], np.arange(len(ix))) or (np.diff(ix) != 1).any():
            raise ValueError('incomplete episode')
        cut = int(.6 * len(ix))
        for t in range(H, len(ix)-H, H):
            early = t + H < cut
            if not early and t-H < cut:
                continue
            group = ('train' if early else 'late') if i < 35 else ('new_early' if early else 'new_late')
            result.append((group, int(ix[t])))
    return result


def video(path):
    import av
    with av.open(path) as f:
        if f.streams.video[0].average_rate != 30:
            raise ValueError('wrong clock')
        for i, frame in enumerate(f.decode(video=0)):
            if abs(float(frame.pts*frame.time_base)*30-i) > .51:
                raise ValueError('camera drift')
            yield frame.reformat(width=32, height=24, format='gray').to_ndarray().ravel()


def measure(ids, frames, states, actions, pixels):
    groups, ts = zip(*windows(ids, frames))
    groups, t = np.array(groups), np.array(ts)
    train = groups == 'train'
    future = states[t+H]
    current = states[t]
    past = t[:, None] + np.arange(-H, 1, 3)
    still = pixels[t].astype(float)
    motion = np.diff(pixels[past].astype(float), axis=1).reshape(len(t), -1)
    threshold = .08 * float(np.ptp(np.r_[current[train], future[train]]))
    predictions = {'persist': current, 'velocity': 2*current-states[t-H]}
    for name, x in [('history', actions[past].reshape(len(t), -1)),
                    ('image', still), ('film', np.column_stack((still, motion)))]:
        predictions[name] = Readout().fit(x[train], future[train]).scores(x)

    def report(mask):
        delta = future[mask]-current[mask]
        def category(d):
            return np.sign(d)*(np.abs(d) > threshold)
        truth = category(delta)
        methods = {}
        for name, value in predictions.items():
            error = np.abs(value[mask] - future[mask])
            hit = category(value[mask]-current[mask]) == truth
            methods[name] = dict(mae=float(error.mean()), hits=int(hit.sum()),
                                 changed_error=float(error[truth != 0].sum()))
        return dict(n=len(delta), opening=int((truth > 0).sum()), closing=int((truth < 0).sum()),
                    episodes=len(np.unique(ids[t[mask]])), methods=methods)
    return dict(train=int(train.sum()), horizon=H, threshold=threshold,
                scores={k: report(groups == k) for k in ('late', 'new_early', 'new_late')} |
                       {'new': report(np.char.startswith(groups, 'new_'))})


if __name__ == '__main__':
    import pyarrow.parquet as pq
    for name, expected in FILES.items():
        with open(name, 'rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
                raise ValueError('archive drift')
    data = pq.read_table('states.parquet')
    pixels = np.column_stack([np.stack(list(video(k+'.mp4'))) for k in ('side', 'up')])
    if len(pixels) != len(data) or len(data) != 11939:
        raise ValueError('synchronization failed')
    result = measure(data['episode_index'].to_numpy(), data['frame_index'].to_numpy(),
                     np.stack(data['observation.state'].to_pylist())[:, -1].astype(float),
                     np.stack(data['action'].to_pylist()), pixels)
    print('PT11AK GRIP ' + json.dumps(result, sort_keys=True, allow_nan=False))
