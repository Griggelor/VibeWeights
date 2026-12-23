"""Rebuild and export optional private branches. Never replace the AP pupil."""
import gzip
import json
from pathlib import Path
import sys
from continue11aq import recover,sensor_cases,selected,visual_cases,windows,Reflect,require,digest
from study11aq import report,Depth,encode
from film11aq import load as movies

DATA = Path('docs/evidence/pt11/depth11aq')


def restore(blob,proof):
    record = json.loads(gzip.decompress(blob))
    require((record['seed'],record['media'],record['source'])==
            (proof['seed'],proof['media'],proof['source']),'different source')
    net = Reflect.load(record['state'])
    student = Reflect.load(record['student'])
    chooser = Depth.load(record['controller'])
    for k,obj in [('state',net),('student',student),('controller',chooser)]:
        require(digest(obj.save())==proof[k],'wrong checkpoint '+k)
    return net,student,chooser


def pack(seed,media,source,models,controller):
    return gzip.compress(encode(dict(seed=seed,media=media,source=source,
        state=models['mixed'].save(),student=models['sleep'].save(),
        controller=controller.save())).encode(),mtime=0)


def export(seed,media,path):
    record, = (r for r in json.loads((DATA/'run.json').read_text())
               if r['media']==media and r['seed']==seed)
    pupil,obj,_,proof = recover(seed)
    if media=='sensor':
        key = selected(proof)
        parts = sensor_cases(pupil.net,key,windows())
        start = Reflect(seed,parts['train'][0].shape[1],obj.experts.save()['experts'][key])
    else:
        parts = visual_cases(pupil.net,movies())
        start = Reflect(seed,parts['train'][0].shape[1])
    models,controller,_ = report(seed,media,start,parts,return_only=True)
    raw = pack(seed,media,record['source'],models,controller)
    restore(raw,record)
    with path.open('xb') as f:
        f.write(raw)


if __name__=='__main__':
    export(int(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
