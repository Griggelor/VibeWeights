"""Exercise the real private heads beside four rebuilt, sealed text readers."""
from pathlib import Path
import tempfile
import json
import sys
import numpy as np
from vibeweights.school11ag import School
from vibeweights.autonomy11an import require
from life11as import DEST, SEEDS, digest
from stream11at import study
from repair11at import study as repair
from apply11as import Application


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
        line = json.loads((DEST/f'line{seed}.json').read_text())
        trace = json.loads((DEST/f'trace{seed}.json').read_text())
        parent = digest(line)
        school.heads['previous'] = Application(line['state'])
        earlier = [(k,i,x) for k in range(4) for i in range(48) for x in range(4)]
        baseline_as = school.query('previous', earlier)
        result = study(seed, line)
        decoder, _ = repair(seed, line, trace)
        weights = [m['head'] for m in result['duplicates']['state']['memory']]
        state = dict(methods=line['state']['methods'], heads=weights)
        school.heads['new'] = Application(state)
        cues = [(k,i,x) for k in range(4) for i in range(4) for x in range(4)]
        scores = school.query('new', cues)
        require(len(scores) == 64 and scores == Application(json.loads(json.dumps(state))).scores(cues),
                'private output drift')
        del school.heads['new']
        require(school.query('new', cues) is None and school.query('previous', earlier) == baseline_as
                and digest(line) == parent, 'removal changed previous head')
        print('PT11AT COURSE', json.dumps(dict(seed=seed, stream=digest(result), repair=digest(decoder),
              previous=digest(baseline_as), scores=digest(scores))))
        require(school.save() == '[]', 'unexpected evidence on host')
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
    print('PT11AT CORE', json.dumps(dict(seed=seed, protection=proof, text=len(labels)*128)))



if __name__=='__main__':
    root = SEEDS[int(sys.argv[1])]
    with tempfile.TemporaryDirectory() as work:
        protected(root,Path(work))
