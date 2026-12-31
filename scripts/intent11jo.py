"""From English requests to portable intent weights. CLINC150, see PT11JO_PLAN."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zlib

import numpy as np

FILES = {'data_full.json':'36923c3705a59e08fe9c3883d8bc2dd966ef93e22cb78ac41171782a698d56e0',
         'domains.json':'b947b579d3b8e74b06f93b01083d8efaff2888b43a3e362533bd88a6e1211b3a'}
SPLITS = ('train','val','test')


def source(path,filename):
    raw = (Path(path)/filename).read_bytes()
    if sha256(raw).hexdigest()!=FILES[filename]:
        raise ValueError('different CLINC150 release')
    return json.loads(raw)


def tokens(text):
    return tuple(re.findall('[a-z0-9]+',text.lower()))


def encode(words):
    v = np.zeros(2048,dtype=np.int64)
    def add(key,weight):
        v[zlib.crc32(key.encode('ascii'))%len(v)] += weight
    for word in words:
        add('w:'+word,4)
        padded = '^'+word+'$'
        for i in range(len(word)):
            add('c:'+padded[i:i+3],1)
    if not v.any():
        raise ValueError('empty request')
    return np.rint(1024*v/np.linalg.norm(v)).astype(np.int64)


def corpus(path):
    domains = source(path,'domains.json')
    content = source(path,'data_full.json')
    known = set()
    result = {}
    for part in SPLITS:
        rows = {key:[] for group in domains.values() for key in group}
        for text,intent in content[part]:
            words = tokens(text)
            if words and words not in known:
                known.add(words)
                rows[intent].append(encode(words))
        result[part] = {area:tuple(np.stack(rows[k]) for k in keys) for area,keys in domains.items()}
    return result


def outsiders(path):
    content = source(path,'data_full.json')
    return {part:np.stack([encode(tokens(text)) for text,_ in content['oos_'+part]]) for part in SPLITS}


def layout(seed,source_id,count):
    from random import Random
    ids = list(range(150))
    for topic in range(10):
        chosen = Random(f'jo-shift-{seed}-{source_id}-{topic}').sample(range(topic*15,topic*15+15),count)
        for i,k in enumerate(chosen):
            ids[k] = chosen[(i+1)%count]
    return ids


def digest(data):
    return sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode('ascii')


def stamp(rows):
    return digest(rows.astype('<i4').tobytes())


def isolated(heads,exam):
    from tempfile import TemporaryDirectory
    import shutil
    import subprocess
    from vibeweights import portable11jo as portable
    with TemporaryDirectory() as d:
        folder = Path(d)
        shutil.copyfile(portable.__file__,folder/'apply.py')
        np.save(folder/'examples.npy',exam,allow_pickle=False)
        stamps = []
        expected = []
        for i,weights in enumerate(heads):
            payload = portable.pack(weights)
            (folder/str(i)).write_bytes(payload)
            stamps.append(digest(payload))
            expected.append(portable.predict(exam,weights)[0])
        raw = subprocess.check_output([sys.executable,'-I','-B','-W','error','apply.py',*stamps],
                                      cwd=d,timeout=120)
        if raw!=np.array(expected,dtype='<i4').tobytes():
            raise ArithmeticError('different portable answer')


def score(w,x,y):
    from vibeweights.portable11jo import predict
    pred,ties = predict(x,w)
    correct = pred==y
    return dict(hits=int(correct.sum()),total=len(pred),ties=ties,
                topics=np.bincount(y[correct]//15,minlength=10).tolist(),answers=stamp(pred),weights=stamp(w))


def stage(local,teachers,central,linear,exam,gold,prior=None):
    from vibeweights.intent11jo import fuse,lookup,unit
    own = unit(local.sum(axis=1))
    found = [lookup(own,d) for d in teachers]
    assignments = {k:[item[k] for item in found] for k in found[0]}
    assignments['stable'] = assignments['mutual'] if prior is None else prior
    both = sum(teachers)
    choices = {k:fuse(own,teachers,p) for k,p in assignments.items()}
    choices.update(own=own,external=unit(both),mean=unit(own+both),size=unit(local.shape[1]*own+32*both),
                   first=unit(own+teachers[0]),central=central,ridge=linear)
    record = dict(scores={k:score(w,exam,gold) for k,w in choices.items()},
                  assign={k:[a.tolist() for a in v] for k,v in assignments.items()})
    return record,choices['mutual'],assignments['mutual']


def school(seed,pool,exam,gold):
    from random import Random
    from vibeweights.intent11jo import unit,fuse,lookup,ridge
    from vibeweights.portable11jo import predict
    slots = [Random(f'jo-{seed}-{k}').sample(range(len(block)),88) for k,block in enumerate(pool)]
    x = np.stack([block[ids] for block,ids in zip(pool,slots,strict=True)])
    if len({row.tobytes() for r in x for row in r})!=150*88:
        raise ValueError('duplicate training features')
    teachers = [unit(x[:,i:i+32].sum(axis=1)) for i in (0,32)]
    initial = x[:,64:72]
    later = x[:,64:]
    early = unit(x[:,:72].sum(axis=1))
    early_linear = ridge(initial)
    cases,packages = [],[]
    review = x[:,72:].reshape(-1,x.shape[2])
    held = []
    for count in (0,7,15):
        masks = [layout(seed,i,count) for i in range(2)]
        messages = [teacher[ids] for teacher,ids in zip(teachers,masks,strict=True)]
        before,head,prior = stage(initial,messages,early,early_linear,exam,gold)
        predicted,_ = predict(review,head)
        held.append((count,masks,messages,before,prior,stamp(predicted)))
        packages.append(head)
    # All pre-revision decisions are bound before learning from the last 16.
    central = unit(x.sum(axis=1))
    linear = ridge(later)
    own = unit(later.sum(axis=1))
    for count,masks,messages,before,prior,asked in held:
        after,revised,_ = stage(later,messages,central,linear,exam,gold,prior)
        keep = messages[1:]
        single = fuse(own,keep,[lookup(own,keep[0])['mutual']])
        none = fuse(own,[],[])
        if not np.array_equal(none,own):
            raise ArithmeticError('incomplete removal')
        packages.extend([revised,single,none])
        cases.append(dict(shift=count,map=digest(wire(masks)),before=before,after=after,lessons=asked,
                          single=score(single,exam,gold),none=score(none,exam,gold)))
    isolated(packages,exam)
    return dict(seed=seed,split=digest(wire(slots)),cases=cases)


def distinct(data):
    seen = set()
    pool,exam,gold = [],[],[]
    for split in SPLITS:
        batches = [r for topic in data[split].values() for r in topic]
        for k,batch in enumerate(batches):
            fresh = []
            for i,row in enumerate(batch):
                key = bytes(row)
                if key not in seen:
                    seen.add(key)
                    fresh.append(i)
                    if split=='test' and i<8:
                        exam.append(row)
                        gold.append(k)
            if split=='train':
                pool.append(batch[fresh])
    return pool,np.stack(exam),np.asarray(gold)


def run(path):
    train,exam,gold = distinct(corpus(path))
    if sum(map(len,train))!=14859 or len(gold)!=1182:
        raise ValueError('different usable intent panel')
    return dict(schema='vw-intent-1',published=0,files=FILES,
                schools=[school(s,train,exam,gold) for s in range(27800,27804)])


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: intent11jo.py CLINC_DIRECTORY')
    print(wire(run(sys.argv[1])).decode())
