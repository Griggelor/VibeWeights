"""Exercise the real private heads beside four rebuilt, sealed text readers."""
from pathlib import Path
import tempfile
import json
import sys
import numpy as np
from vibeweights.school11ag import School
from vibeweights.autonomy11an import require
from life11as import DEST, SEEDS, digest
from campus11au import Bank, Course, DATA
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
        previous = json.loads((DATA/f'line{seed}.json').read_text())
        parent = digest(line)
        school.heads['previous'] = Application(line['state'])
        earlier = [(k,i,x) for k in range(4) for i in range(48) for x in range(4)]
        baseline_as = school.query('previous', earlier)
        bank=Bank('material.npz')
        path=Path('student')
        info=json.loads((path/'free-16384.json').read_text())
        learner=Course.resume(bank,path/info['file'],info['token'])
        require(learner.origin==digest(previous) and learner.seed==seed,'wrong parent')
        require(learner.exam()==info['exams'][-1],'delayed exam differs')
        active=previous['stream']['duplicates']['state']['memory']
        school.heads['history']=Application(dict(methods=line['state']['methods'],
                                               heads=[m['head'] for m in active]))
        cues=[(k,i,x) for k in range(4) for i in range(4) for x in range(4)]
        retained=school.query('history',cues)
        for key,head in learner.heads.items():
            school.heads[key]=head
            features=bank.encode(key,bank.test[key][0][:32])
            require(np.array_equal(school.query(key,features),head.scores(features)),'registration drift')
        school.heads['new']=Application(dict(methods=line['state']['methods'],
                                           heads=[m.head.save() for m in learner.history.live]))
        scores=school.query('new',cues)
        for key in ['new',*learner.heads]:
            del school.heads[key]
            require(school.query(key,cues) is None,'withdrawal failed')
        require(school.query('history',cues)==retained and school.query('previous',earlier)==baseline_as
                and digest(line)==parent,'parent changed')
        print('PT11AU CHECK',json.dumps(dict(seed=seed,token=info['token'],scores=digest(scores),
                                             before=digest(retained),restored=True)))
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
    print('PT11AU CORE', json.dumps(dict(seed=seed, protection=proof, text=len(labels)*128)))



if __name__=='__main__':
    root = SEEDS[int(sys.argv[1])]
    with tempfile.TemporaryDirectory() as work:
        protected(root,Path(work))
