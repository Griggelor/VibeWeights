"""Paired long courses on fresh photo items and nonoverlapping video windows."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import re
import sys
import tempfile
import zipfile
import numpy as np
from episodes11ah import capture
from photo11ag import samples, encoder
from video11ah import decode, visible
from course11ah import prepare_one, SEEDS
from methods11aj import run as methods
from retention11ag import (reference, sealed, initial, TURNS, restore, panel, text_probe, text,
                           require, digest, encode, read, COUNT, audit)
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.school11ag import School
from vibeweights.course11ai import pack, withdraw
from vibeweights.course11aj import SUBJECTS, ARMS, schedule, train_course, probe


def tail(clips, labels):
    with zipfile.ZipFile(clips) as z:
        entries = []
        for name in sorted(z.namelist()):
            if name.lower().endswith('.avi'):
                m = re.search(r'EXP_([A-Za-z]+)(\d+)_(\d+)_(.+?)_cam(\d+)_frames_(\d+)_(\d+)\.avi$', name)
                entries.append((name,m[1],int(m[3]),int(m[5])))
        actors = sorted({r[1] for r in entries})
        require(len(actors) == 7, 'unexpected actors')
        rows = []
        for name,actor,label,camera in entries:
            if actor in actors[-2:]:
                frames = decode(z.read(name))
                if len(frames) >= 53:
                    rows.append((labels.index(label), actors.index(actor),camera,frames[29:53].copy()))
        require(len(rows) == 280, 'wrong number of later clips')
        return rows


def material(folder, archive, weights, clips):
    rows, _, labels = capture(clips)
    require(labels == [1,2,3,4,5,6,7,8,9,10,12], 'film vocabulary')
    rows['test'] = tail(clips,labels)
    groups, manifest = samples(archive, EvidenceLedger(folder/'journal.jsonl'), extra_eval=48)
    require(manifest == 'd6dfe78862285999b53623200678ca923829d9a07f61a70e04a21c923caa38d7', 'photo drift')
    groups['eval'] = [r for i, r in enumerate(groups['eval']) if i % 96 >= 80]
    net = encoder(weights)
    def data(images, films):
        pics, vids = groups[images], rows[films]
        return dict(flower=(pack(net([r[0] for r in pics])), np.array([r[1] for r in pics])),
                    film=(pack(np.stack([r[0] for r in visible(vids)])), np.array([r[0] for r in vids])))
    sources = [(person, label) for label, person, camera, frames in rows['train']]
    return data('train','train'), data('calibration','cal'), data('eval','test'), sources, manifest


def experiment(seed, data, reader, prompts):
    train,cal,test,sources,manifest = data
    old = {p:reader(p) for p in prompts}
    school = School(reader)
    plan = schedule(seed,train)
    results, models = {}, {}
    kept, removed = withdraw(plan,sources,sources[0])
    mask = np.array([s != sources[0] for s in sources])
    reduced = dict(train,film=tuple(arr[mask] for arr in train['film']))
    mapping = mask.cumsum()-1
    clean_plan = dict(plan,film=[[int(mapping[i]) for i in batch if mask[i]] for batch in plan['film']])
    for mode in ARMS:
        net, stats = train_course(mode,seed,train,plan,test,restart=True)
        repeated, _ = train_course(mode,seed,train,plan)
        require(net.equal(repeated) and stats['steps']==1536,'replay drift')
        rebuilt, _ = train_course(mode,seed,train,kept,restart=True)
        clean, _ = train_course(mode,seed,reduced,clean_plan)
        require(rebuilt.equal(clean) and not np.array_equal(rebuilt.p,net.p),'failed withdrawal')
        if mode == 'private':
            ids = net.active(0)
            require(np.array_equal(net.p[ids],rebuilt.p[ids]),'unexpected private drift')
        results[mode] = stats
        models[mode] = net
    require(len({(v['slots'],v['exposures']) for v in results.values()})==1,'unequal budget')
    tests = probe(seed,cal,test,dict(raw=None,**models))
    school.heads['course'] = models['grow']
    predictions = {k:models['grow'].forward(c,test[k][0])[1][:,:(5,11)[c]].argmax(1)
                   for c,k in enumerate(SUBJECTS)}
    tasks = methods(predictions,{k:y for k,(x,y) in test.items()},seed)
    for p, expected in old.items():
        actual = school.query(p)
        require(all(np.array_equal(v,actual[k]) for k,v in expected.items()),'text changed')
    return dict(arms=results, transfer=tests, methods=tasks, text=len(prompts)*128, manifest=manifest,
                sizes={c:[len(d[c][0]) for d in (train,cal,test)] for c in SUBJECTS},
                restart=True, withdrawn=len(removed), clean_replay=True)

def line(seed, folder, data):
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed), TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        result = experiment(seed, data, text_probe(t,book,x,old), [text(t,k) for k in labels])
        require(digest(encode(book)) == ref['seals'][-1] and origin == ref['origin'] and
                digest([t.base.state(),t.stock]) == ref['frozen'], 'changed text weights')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g] == ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof == ref['proof'], 'core drift')
    return dict(result, seed=seed, protection=proof)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        with ProcessPoolExecutor(4) as pool:
            list(pool.map(prepare_one, [(s,folder) for s in SEEDS]))
        print('Four sealed lines verified', flush=True)
        data = material(folder, *sys.argv[1:])
        for seed in SEEDS:
            result = line(seed,folder,data)
            print('PT11AJ COURSE '+encode(result), flush=True)
