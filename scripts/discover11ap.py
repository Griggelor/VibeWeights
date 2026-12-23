"""Discover student-selected goals without opening witness or confirmation rows."""
import sys
import json
import tempfile
from pathlib import Path
import numpy as np
from episodes11ap import episodes
from inquiry11ao import run, fingerprint, datasets, DATA, SEEDS, School, Routes, encode, digest, require
from vibeweights.explore11ap import Explorer, senses, counts, replay, query, answer

SOURCE = DATA/'inquiry11ao'
DEST = DATA/'exploration11ap'


def emit(tag,**row):
    line = 'PT11AP '+tag+' '+encode(row)
    require(len(line)<7400,'large row')
    print(line,flush=True)


def parent(seed):
    first,_ = datasets()
    live,rows,states = run(seed,'free',*first[:3])
    proof = next(r for r in json.loads((SOURCE/'restart.json').read_text()) if r['seed']==seed)
    require(fingerprint(live)==proof['original'] and digest(rows)==proof['history']
            and rows==json.loads((SOURCE/f'events{seed}.json').read_text()),'failed to recover AO')
    return live,Routes.load(states[0]),first


def life(seed,origin,cache,restart=False,removed=-1):
    obj = Explorer(seed,origin)
    seals = []
    for t in range(len(cache[0])):
        if t%120==0:
            saved = obj.save()
            seals.append(digest(saved))
            if restart:
                obj = Explorer.load(json.loads(encode(saved)),origin)
        obj.step(cache,t==removed)
    seals.append(digest(obj.save()))
    return obj,seals


def discover(seed):
    live,_,_ = parent(seed)
    origin = fingerprint(live)
    rows,manifest = episodes('explore')
    cache = senses(live.net,rows)
    obj,seals = life(seed,origin,cache)
    restored,duplicate = life(seed,origin,cache,True)
    require(seals==duplicate and restored.rows==obj.rows,'restart divergence')
    require(replay(seed,cache,obj.rows).save()==obj.experts.save(),'replay divergence')
    first = next(r['t'] for r in obj.rows if r['action']=='ask')
    reduced = life(seed,origin,cache,removed=first)[1][-1]
    altered = tuple(v.copy() for v in cache)
    for v in altered:
        v[first] = np.nan
    second = life(seed,origin,altered,removed=first)[1][-1]
    require(reduced==second and reduced!=seals[-1],'removal did not isolate episode')
    require(fingerprint(live)==origin,'changed parent')
    emit('LIFE',seed=seed,origin=origin,seals=seals,reloaded=duplicate[-1],history=digest(obj.rows),
         removed=first,withdrawn=reduced,altered=second,goals=counts(obj.rows),
         proposed=sorted(obj.policy),manifest=digest(manifest))
    for j in range(0,len(obj.rows),20):
        emit('EVENTS',seed=seed,rows=obj.rows[j:j+20])
    return obj.experts



def protected(seed,folder):
    from course11ah import prepare_one
    from retention11ag import (reference,sealed,initial,restore,TURNS,panel,text_probe,text,
                               digest as proof_digest,encode as proof_encode,read,COUNT,audit)
    prepare_one((seed,folder))
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed),TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        reader = text_probe(t,book,x,old)
        baseline = {text(t,k):reader(text(t,k)) for k in labels}
        school = School(reader)
        active = discover(seed)
        school.heads['exploration'] = active
        for cue,answers in baseline.items():
            current = school.query(cue)
            require(all(np.array_equal(current[k],v) for k,v in answers.items()),'text drift')
        require(proof_digest(proof_encode(book))==ref['seals'][-1] and origin==ref['origin'] and
                proof_digest([t.base.state(),t.stock])==ref['frozen'],'frozen state changed')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g]==ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof==ref['proof'],'core drift')
    emit('CORE',seed=seed,protection=proof,text=len(labels)*128)



if __name__=='__main__':
    root = SEEDS[int(sys.argv[1])]
    with tempfile.TemporaryDirectory() as work:
        protected(root,Path(work))
