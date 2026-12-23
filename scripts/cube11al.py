"""TriFinger real logs. Inputs are explicitly cut off at the decision time."""
import hashlib
import json
import sys
import numpy as np
from vibeweights.action11ah import Readout

JOBS = ((7633,7636,7645), (7651,7657,8173), (8171,8172,8208), (8164,8166,8168))


def align(mapping, stamps, confidence):
    mapping = np.asarray(mapping)
    times = np.asarray(stamps, float)
    if np.median(np.diff(times)) > 1:
        times /= 1000
    if not .07 < np.median(np.diff(times)) < .14:
        raise ValueError('unexpected camera clock')
    valid, first = np.unique(mapping, return_index=True)
    robot = dict(zip(valid.tolist(), first.tolist()))
    rows = []
    for t in range(int(valid.min())+6, min(len(times), int(valid.max())+1)-6, 3):
        time = times[t]
        prev = t-6
        future = t+int(np.argmin(abs(times[t:t+7]-time-.5)))
        if (all(i in robot and confidence[i] >= .7 for i in [prev,t,future]) and
                .45 <= times[future]-time <= .55 and .45 < time-times[prev] < .8):
            rows.append((prev,t,future,robot[t]))
    if len(rows) < 20:
        raise ValueError('insufficient high-confidence observations')
    return np.array(rows).T


def features(job, file):
    import zarr
    import cv2
    with open(file, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    d = zarr.open_group(file, mode='r')
    pose = d.object_pose.position[:]
    times = d.image_timestamps[:].astype(float)
    prev,t,future,r = align(d.map_robot_to_camera_index[:], times, d.object_pose.confidence[:])
    # Each stream is decoded once. Do not select frames based on model performance.
    def picture(raw):
        bgr = cv2.cvtColor(raw, cv2.COLOR_BAYER_BG2BGR)
        small = cv2.resize(bgr, (18,18), interpolation=cv2.INTER_AREA).astype(float)
        return np.column_stack((small.mean(2), small[:,:,2]-small[:,:,1], small[:,:,0]-small[:,:,1])).ravel()
    frames = d.images[:]
    cameras = [np.stack([picture(img) for img in frames[:,i]]) for i in (0,1)]
    del frames
    x = np.column_stack([a[t] for a in cameras])
    v = np.column_stack([a[t]-a[t-3] for a in cameras])
    v2 = np.column_stack([a[t-3]-a[prev] for a in cameras])
    actions = d.applied_action.torque[:]
    ix = np.maximum(0,r[:,None]+np.arange(-500,1,100))
    commands = np.nan_to_num(actions[ix],nan=0.).reshape(len(t),-1)
    force = d.observation.tip_force[:]
    touch = (force[r].max(axis=1) > .05)
    goal = np.asarray(d.attrs['goal']['goal']['position'])
    ratio = (times[future]-times[t])/(times[t]-times[prev])
    obj = pose[t]
    delta = np.linalg.norm(pose[future]-obj,axis=1)
    # The same 6-frame blind interval for all re-entry policies.
    anchor = cameras[0][prev]
    base = np.column_stack((anchor, cameras[0][t]))
    pair = np.column_stack((base, cameras[1][t]))
    stale = np.column_stack((base, cameras[1][prev]))
    first, last = int(t[0]), int(t[-1])
    joint = d.observation.position[:]
    touched = np.flatnonzero(force.max(axis=1) > .05)
    def evidence(i):
        return dict(xyz=pose[i].tolist(), distance=float(np.linalg.norm(pose[i]-goal)))
    contact = None
    if len(touched):
        start = int(d.map_robot_to_camera_index[int(touched[0])])
        contact = dict(index=start, before=evidence(max(0,start-5)), after=evidence(min(start+5,len(pose)-1)))
    info = dict(job=job, sha256=digest, robot=d.attrs['robot_name'], n=len(t), contact=contact,
                start=evidence(first), end=evidence(last), goal=goal.tolist(),
                joint_change=float(np.linalg.norm(joint[r[-1]]-joint[r[0]])),
                moved=int((delta>=.02).sum()), contact_samples=int(touch.sum()),
                lifted=int((obj[:,2]>.0825).sum()), near_goal=int((np.linalg.norm(obj-goal,axis=1)<.02).sum()))
    return dict(info=info, before=obj, future=pose[future], moving=delta>=.02, touch=touch,
                velocity=obj+(obj-pose[prev])*ratio[:,None],
                forecasts=dict(movie=np.column_stack((x,v,v2)), image=x, commands=commands),
                returns=dict(first=base, second=pair, stale=stale))


def errors(y, pred, moving, touch):
    error = np.linalg.norm(pred-y,axis=1)*1000
    if not np.isfinite(error).all():
        raise ValueError('nonfinite output')
    return {k:dict(n=len(v), mm_sum=float(v.sum()), within20=int((v<20).sum()))
            for k,v in [('all',error), ('movement',error[moving]), ('still',error[~moving]),
                        ('force',error[touch]), ('no_force',error[~touch])]}


def measure(rows):
    a,b,test = rows
    if len(set(r['info']['robot'] for r in rows)) != 1:
        raise ValueError('rig mismatch')
    def score(y, pred):
        return errors(test[y], pred, test['moving'], test['touch'])
    def trial(task, target):
        y = np.vstack((a[target], b[target]))
        result = {}
        for name, value in test[task].items():
            x = np.vstack((a[task][name], b[task][name]))
            model = Readout().fit(x,y)
            result[name] = score(target,model.scores(value))
            if task == 'returns' and name == 'second':
                result['late_input'] = score(target,model.scores(test[task]['stale']))
        return result
    future = trial('forecasts','future')
    for key in ('before','velocity'):
        future[key] = score('future', test[key])
    return dict(jobs=[r['info'] for r in rows], forecast=future, reentry=trial('returns','before'))


if __name__ == '__main__':
    import cv2
    cv2.setNumThreads(1)
    rows = [features(j,str(j)+'.zip') for j in JOBS[int(sys.argv[1])]]
    print('PT11AL CUBE '+json.dumps(measure(rows),separators=(',',':'),allow_nan=False))
