"""Portable checkpoints include the frozen parent, personal memories and experts.

Only observations actually acquired by the pupil enter the AP checkpoint through
its history and derived state. Input archives are referenced, not redistributed.
"""
import base64
import gzip
import json
from pathlib import Path
import sys
from discover11ap import (SEEDS,DEST,parent,life,episodes,senses,Explorer,digest,encode,
                          fingerprint,require)
from vibeweights.inquiry11ao import Pupil


def checkpoint(pupil,obj,manifest):
    raw,meta = pupil.save()
    require(fingerprint(pupil)==obj.origin,'wrong pupil')
    return gzip.compress(encode(dict(parent=base64.b64encode(raw).decode('ascii'),
                                     meta=meta,exploration=obj.save(),
                                     manifest=manifest)).encode(),mtime=0)


def restore(payload,train,proof,index):
    data = json.loads(gzip.decompress(payload))
    require(data['manifest']==proof['manifest'],'different source archive')
    pupil = Pupil.load((base64.b64decode(data['parent'],validate=True),data['meta']),train)
    require(fingerprint(pupil)==proof['origin'],'wrong origin')
    obj = Explorer.load(data['exploration'],proof['origin'])
    require(len(obj.rows)==120*index and digest(obj.save())==proof['seals'][index],
            'wrong private state')
    return pupil,obj


def export(seed,index,path):
    require(seed in SEEDS and 0<=index<=6,'invalid pupil or time')
    proof = next(r for r in json.loads((DEST/'life.json').read_text()) if r['seed']==seed)
    pupil,_,data = parent(seed)
    raw,manifest = episodes('explore')
    cache = senses(pupil.net,raw)
    obj,seals = life(seed,proof['origin'],tuple(x[:120*index] for x in cache))
    require(seals==proof['seals'][:index+1],'different prior experience')
    package = checkpoint(pupil,obj,digest(manifest))
    restore(package,data[0],proof,index)
    with path.open('xb') as f:
        f.write(package)


if __name__=='__main__':
    export(int(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]))
