"""Held-out TriFinger object forecasts from non-image Zarr chunks only."""
import json
import sys
import zipfile
import numpy as np
from cube11al import JOBS

KEYS = ('observation/tip_force/', 'observation/position/', 'applied_action/torque/',
        'object_pose/position/', 'object_pose/confidence/', 'map_robot_to_camera_index/',
        'image_timestamps/')
CANDIDATES = ('state', 'force', 'torque', 'combined')


def load_job(job):
    import fsspec
    import zarr
    url = f'https://download.is.tue.mpg.de/rrc2020/zarr/{job}.zip'
    with fsspec.open(url, 'rb', block_size=1024*1024, cache_type='blockcache') as f:
        with zipfile.ZipFile(f) as z:
            store = {k: z.read(k) for k in z.namelist()
                     if k in ('.zgroup', '.zattrs') or k.startswith(KEYS)}
    d = zarr.open_group(store, mode='r')
    def array(key):
        return zarr.open_array(store,mode='r',path=key)[:]
    return prepare(job, d.attrs['robot_name'], np.asarray(d.attrs['goal']['goal']['position']),
                   array('object_pose/position'), array('object_pose/confidence'),
                   array('image_timestamps'), array('map_robot_to_camera_index'),
                   array('observation/position'), array('observation/tip_force'),
                   array('applied_action/torque'))


def prepare(job, robot, goal, pose, confidence, stamps, mapping, joints, force, torque):
    pose, confidence = np.asarray(pose, float), np.asarray(confidence, float)
    stamps, mapping = np.asarray(stamps, float), np.asarray(mapping, int)
    joints, force, torque = map(lambda x: np.asarray(x, float), (joints, force, torque))
    if len(force) < 201 or len(mapping) != len(force) or len(joints) != len(force) or len(torque) != len(force):
        raise ValueError('invalid robot stream lengths')
    if np.median(np.diff(stamps)) > 1:
        stamps = stamps / 1000
    if not .07 < np.median(np.diff(stamps)) < .14 or not np.all(np.diff(stamps) > 0):
        raise ValueError('unexpected camera clock')
    base = np.median(force[:200], axis=0)
    mad = np.median(np.abs(force[:200] - base), axis=0)
    cut = base + np.maximum(.05, 6 * mad)
    contact = ((force > cut).sum(axis=1) >= 2)
    valid, first = np.unique(mapping, return_index=True)
    robot_index = dict(zip(valid.tolist(), first.tolist()))
    rows = []
    for t in range(6, min(len(stamps), len(pose), len(confidence))):
        prev = t - 6
        end = min(t + 7, len(stamps), len(pose), len(confidence))
        if end <= t:
            continue
        future = t + int(np.argmin(np.abs(stamps[t:end] - stamps[t] - .5)))
        if (all(i in robot_index and confidence[i] >= .7 for i in (prev, t, future))
                and .45 <= stamps[future] - stamps[t] <= .55
                and .45 < stamps[t] - stamps[prev] < .8
                and robot_index[t] >= 500):
            rows.append((prev, t, future, robot_index[t], robot_index[future]))
    if not rows:
        raise ValueError('no valid windows')
    prev, t, future, r, rf = np.asarray(rows).T
    finite = (np.isfinite(pose[prev]).all(1) & np.isfinite(pose[t]).all(1) &
              np.isfinite(pose[future]).all(1) & np.isfinite(joints[r]).all(1) &
              np.isfinite(force[r]).all(1) & np.isfinite(force[rf]).all(1) & np.isfinite(torque[r]).all(1))
    prev, t, future, r, rf = (v[finite] for v in (prev, t, future, r, rf))
    if not len(t) or not np.isfinite(goal).all() or not np.isfinite(cut).all():
        raise ValueError('no finite data or invalid calibration')
    ratio = (stamps[future] - stamps[t]) / (stamps[t] - stamps[prev])
    delta = pose[future] - pose[t]
    moving = np.linalg.norm(delta, axis=1) >= .02
    near = np.linalg.norm(pose[future] - goal, axis=1) < .02
    now_near = np.linalg.norm(pose[t] - goal, axis=1) < .02
    state = np.column_stack((pose[t], pose[t] - pose[prev], pose[t] - goal, joints[r]))
    tip = np.clip((force[r] - base) / np.maximum(cut - base, 1e-6), -10, 10)
    # All torque samples are at or before the decision time.
    ti = r[:, None] + np.arange(-500, 1, 100)
    tq = np.nan_to_num(torque[ti], nan=0., posinf=0., neginf=0.).reshape(len(r), -1)
    x = dict(state=state, force=np.column_stack((state, tip)),
             torque=np.column_stack((state, tq)), combined=np.column_stack((state, tip, tq)))
    y = np.column_stack((delta, contact[rf], moving, near)).astype(float)
    return dict(job=int(job), robot=str(robot), x=x, y=y, before=pose[t],
                velocity=pose[t] + (pose[t] - pose[prev]) * ratio[:, None],
                current_contact=contact[r], current_near=now_near,
                baseline=base.tolist(), threshold=cut.tolist())


class Model:
    def fit(self, x, y):
        self.mean = x.mean(axis=0)
        self.scale = np.maximum(x.std(axis=0), 1e-6)
        z = np.clip((x - self.mean) / self.scale, -5, 5)
        z = np.column_stack((np.ones(len(z)), z))
        penalty = np.eye(z.shape[1]) * 10
        penalty[0, 0] = 0
        self.weights = np.linalg.solve(z.T @ z + penalty, z.T @ y)
        return self

    def predict(self, x):
        z = np.clip((x - self.mean) / self.scale, -5, 5)
        out = np.column_stack((np.ones(len(z)), z)) @ self.weights
        out[:, 3:] = np.clip(out[:, 3:], 0, 1)
        return out


def metrics(data, pred, mask):
    y = data['y'][mask]
    if not len(y):
        return dict(n=0, mm=None, brier=[None] * 3, positives=[0] * 3)
    p = pred[mask]
    return dict(n=len(y), mm=float(np.linalg.norm(p[:, :3] - y[:, :3], axis=1).mean() * 1000),
                brier=np.mean((p[:, 3:] - y[:, 3:]) ** 2, axis=0).tolist(),
                positives=y[:, 3:].sum(axis=0).astype(int).tolist())


def fixed(train, test):
    n = len(test['y'])
    prevalence = np.vstack([r['y'] for r in train])[:, 3:].mean(axis=0)
    a = np.column_stack((np.zeros((n, 3)), np.tile(prevalence, (n, 1))))
    b = np.column_stack((test['velocity'] - test['before'], test['current_contact'],
                         np.zeros(n), test['current_near'])).astype(float)
    return dict(prevalence_still=a, persistence_velocity=b)


def measure(rows):
    a, b, test = rows
    if len({r['robot'] for r in rows}) != 1 or len({r['job'] for r in rows}) != 3:
        raise ValueError('rig mismatch or repeated job')
    cv = {}
    for name in CANDIDATES:
        losses = []
        for train, valid in ((a, b), (b, a)):
            p = Model().fit(train['x'][name], train['y']).predict(valid['x'][name])
            m = metrics(valid, p, np.ones(len(p), bool))
            losses.append(m['mm'] / 20 + sum(m['brier']))
        cv[name] = float(np.mean(losses))
    chosen = min(CANDIDATES, key=lambda n: cv[n])
    predictions = fixed((a, b), test)
    for name in CANDIDATES:
        predictions[name] = Model().fit(np.vstack((a['x'][name], b['x'][name])),
                                        np.vstack((a['y'], b['y']))).predict(test['x'][name])
    y = test['y']
    masks = dict(all=np.ones(len(y), bool), movement=y[:, 4] == 1, still=y[:, 4] == 0,
                 unsuccessful=y[:, 5] == 0, contact=y[:, 3] == 1, near_goal=y[:, 5] == 1)
    results = {name: {group: metrics(test, pred, mask) for group, mask in masks.items()}
               for name, pred in predictions.items()}
    controls = [results[n]['all'] for n in ('prevalence_still', 'persistence_velocity')]
    selected = results[chosen]['all']
    classes = all(0 < n < len(y) for n in selected['positives']) and all(masks[g].any() for g in ('movement', 'still', 'unsuccessful'))
    passed = (selected['mm'] < min(c['mm'] for c in controls) and
              all(selected['brier'][i] <= min(c['brier'][i] for c in controls) for i in range(3)))
    return dict(jobs=[r['job'] for r in rows], robot=test['robot'],
                calibration=[dict(job=r['job'], baseline=r['baseline'], threshold=r['threshold']) for r in rows],
                cv=cv, chosen=chosen, gate=('pass' if passed else 'fail') if classes else 'open', results=results)


if __name__ == '__main__':
    shard = int(sys.argv[1])
    if shard not in range(len(JOBS)):
        raise ValueError('shard must be 0..3')
    result = measure([load_job(job) for job in JOBS[shard]])
    models = result.pop('results')
    for key, metrics in models.items():
        print('PT11AM OBJECT ' + json.dumps(dict(result, model=key, metrics=metrics),
              separators=(',', ':'), allow_nan=False), flush=True)
