"""Audit contact proxies with per-finger offset and independent before/after positions."""
import json
import sys
import zipfile
import numpy as np
from cube11al import JOBS


def contact(force, minimum=.05):
    # Per-finger resting assumption only. Require 2 channels elevated for 50 consecutive samples.
    baseline = np.median(force[:200],axis=0)
    mad = np.median(abs(force[:200]-baseline),axis=0)
    threshold = baseline + np.maximum(minimum,6*mad)
    elevated = ((force > threshold).sum(1)>=2).astype(int)
    starts = np.flatnonzero(np.convolve(elevated,np.ones(50,int),'valid')==50)
    starts = starts[starts>=200]
    return baseline,threshold,(int(starts[0]) if len(starts) else None), int(elevated.sum())


def inspect(job):
    import fsspec
    import zarr
    link = f'https://download.is.tue.mpg.de/rrc2020/zarr/{job}.zip'
    # Fetch only the relevant chunks and metadata rather than all three image streams.
    keys = ('observation/tip_force/', 'object_pose/position/', 'object_pose/confidence/',
            'map_robot_to_camera_index/', 'observation/position/')
    with fsspec.open(link,'rb',block_size=1024*1024,cache_type='blockcache') as f:
        with zipfile.ZipFile(f) as z:
            store = {k:z.read(k) for k in z.namelist() if k.startswith(keys)}
    def load(key):
        return zarr.open_array(store,mode='r',path=key)[:]
    force = load('observation/tip_force')
    position = load('object_pose/position')
    confidence = load('object_pose/confidence')
    mapping = load('map_robot_to_camera_index')
    joints = load('observation/position')
    def describe(minimum):
        base,cut,idx,above = contact(force,minimum)
        info = dict(minimum=minimum,baseline=base.tolist(),cut=cut.tolist(),sample=idx,elevated=above)
        if idx is not None:
            a,b = max(idx-500,0),min(idx+1000,len(mapping)-1)
            i,j = int(mapping[a]), int(mapping[b])
            info.update(before=position[i].tolist(), after=position[j].tolist(),
                        confidence=[float(confidence[i]),float(confidence[j])],
                        displacement_mm=1000*float(np.linalg.norm(position[j]-position[i])),
                        joint_change=float(np.linalg.norm(joints[b]-joints[a])))
        return info
    return dict(job=job,rows=[describe(v) for v in (.03,.05,.1)])


if __name__ == '__main__':
    for job in JOBS[int(sys.argv[1])]:
        print('PT11AL FORCE '+json.dumps(inspect(job),allow_nan=False),flush=True)
